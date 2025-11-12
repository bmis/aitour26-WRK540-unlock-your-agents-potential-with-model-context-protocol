#!/bin/bash
# Helper script to find PostgreSQL connection information in Azure
# Run this to get the connection string for your PostgreSQL database

set -e

RESOURCE_GROUP="rg-zava-agent-wks-28102025"

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}PostgreSQL Connection String Finder${NC}"
echo -e "${GREEN}========================================${NC}"

echo -e "\n${YELLOW}Searching for PostgreSQL servers in resource group: $RESOURCE_GROUP${NC}"

# Check if Azure CLI is installed
if ! command -v az &> /dev/null; then
    echo -e "${RED}Error: Azure CLI is not installed${NC}"
    exit 1
fi

# Check if logged in
if ! az account show &>/dev/null; then
    echo -e "${RED}Error: Not logged in to Azure. Run 'az login' first.${NC}"
    exit 1
fi

# Find PostgreSQL flexible servers
echo -e "\n${YELLOW}Looking for PostgreSQL Flexible Servers...${NC}"
SERVERS=$(az postgres flexible-server list --resource-group "$RESOURCE_GROUP" --query "[].name" -o tsv 2>/dev/null)

if [ -z "$SERVERS" ]; then
    echo -e "${RED}No PostgreSQL Flexible Servers found in resource group: $RESOURCE_GROUP${NC}"
    
    # Try to find regular PostgreSQL servers (old version)
    echo -e "\n${YELLOW}Trying to find PostgreSQL Single Servers (legacy)...${NC}"
    SERVERS=$(az postgres server list --resource-group "$RESOURCE_GROUP" --query "[].name" -o tsv 2>/dev/null)
    
    if [ -z "$SERVERS" ]; then
        echo -e "${RED}No PostgreSQL servers found.${NC}"
        echo -e "\n${YELLOW}Available resource groups:${NC}"
        az group list --query "[].name" -o table
        exit 1
    fi
fi

echo -e "${GREEN}Found PostgreSQL server(s):${NC}"
echo "$SERVERS"

# For each server, get details
for SERVER in $SERVERS; do
    echo -e "\n${GREEN}================================================${NC}"
    echo -e "${GREEN}Server: $SERVER${NC}"
    echo -e "${GREEN}================================================${NC}"
    
    # Get server details
    SERVER_INFO=$(az postgres flexible-server show --name "$SERVER" --resource-group "$RESOURCE_GROUP" 2>/dev/null || az postgres server show --name "$SERVER" --resource-group "$RESOURCE_GROUP" 2>/dev/null)
    
    HOSTNAME=$(echo "$SERVER_INFO" | grep -o '"fullyQualifiedDomainName": "[^"]*"' | cut -d'"' -f4)
    if [ -z "$HOSTNAME" ]; then
        HOSTNAME="${SERVER}.postgres.database.azure.com"
    fi
    
    echo -e "${YELLOW}Hostname:${NC} $HOSTNAME"
    
    # List databases
    echo -e "\n${YELLOW}Databases on this server:${NC}"
    az postgres flexible-server db list --server-name "$SERVER" --resource-group "$RESOURCE_GROUP" --query "[].name" -o table 2>/dev/null || \
    az postgres db list --server-name "$SERVER" --resource-group "$RESOURCE_GROUP" --query "[].name" -o table 2>/dev/null
    
    # Show firewall rules
    echo -e "\n${YELLOW}Firewall rules:${NC}"
    az postgres flexible-server firewall-rule list --name "$SERVER" --resource-group "$RESOURCE_GROUP" --query "[].{Name:name, StartIP:startIpAddress, EndIP:endIpAddress}" -o table 2>/dev/null || \
    az postgres server firewall-rule list --server-name "$SERVER" --resource-group "$RESOURCE_GROUP" --query "[].{Name:name, StartIP:startIpAddress, EndIP:endIpAddress}" -o table 2>/dev/null
    
    echo -e "\n${GREEN}Connection String Format:${NC}"
    echo -e "${YELLOW}postgresql://USERNAME:PASSWORD@${HOSTNAME}:5432/DATABASE_NAME${NC}"
    
    echo -e "\n${GREEN}Example with common values:${NC}"
    echo -e "${YELLOW}postgresql://store_manager:YourPassword@${HOSTNAME}:5432/zava${NC}"
    
    echo -e "\n${GREEN}To use in deploy_to_azure.sh:${NC}"
    echo -e "${YELLOW}POSTGRES_URL=\"postgresql://store_manager:YOUR_PASSWORD@${HOSTNAME}:5432/zava\"${NC}"
done

echo -e "\n${GREEN}================================================${NC}"
echo -e "${GREEN}Next Steps:${NC}"
echo -e "${GREEN}================================================${NC}"
echo -e "1. Copy the connection string above"
echo -e "2. Replace USERNAME and PASSWORD with actual values"
echo -e "3. Edit deploy_to_azure.sh and update POSTGRES_URL variable"
echo -e "4. Run ./deploy_to_azure.sh"

echo -e "\n${YELLOW}Need to reset admin password?${NC}"
echo -e "az postgres flexible-server update --name $SERVER --resource-group $RESOURCE_GROUP --admin-password NewPassword123!"
