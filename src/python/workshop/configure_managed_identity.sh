#!/bin/bash
# Enable Managed Identity and configure Azure RBAC permissions
# Run this after deploying the app to grant necessary permissions

set -e

RESOURCE_GROUP="rg-zava-agent-wks-28102025"
APP_NAME="webapp-zava-agent-wks-28102025"
SUBSCRIPTION_ID=$(az account show --query id -o tsv)

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Configure Managed Identity & Permissions${NC}"
echo -e "${GREEN}========================================${NC}"

# Step 1: Enable System-Assigned Managed Identity
echo -e "\n${YELLOW}Step 1: Enabling System-Assigned Managed Identity...${NC}"
IDENTITY_PRINCIPAL_ID=$(az webapp identity assign \
    --name "$APP_NAME" \
    --resource-group "$RESOURCE_GROUP" \
    --query principalId -o tsv)

if [ -z "$IDENTITY_PRINCIPAL_ID" ]; then
    echo -e "${RED}Failed to enable Managed Identity${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Managed Identity enabled${NC}"
echo -e "${GREEN}Principal ID: $IDENTITY_PRINCIPAL_ID${NC}"

# Wait for identity to propagate
echo -e "${YELLOW}Waiting for identity to propagate (30 seconds)...${NC}"
sleep 30

# Step 2: Assign Cognitive Services User role (for Azure AI)
echo -e "\n${YELLOW}Step 2: Assigning 'Cognitive Services User' role...${NC}"

# Get all Cognitive Services accounts in the resource group
AI_RESOURCES=$(az cognitiveservices account list \
    --resource-group "$RESOURCE_GROUP" \
    --query "[].id" -o tsv)

if [ -z "$AI_RESOURCES" ]; then
    echo -e "${YELLOW}No Cognitive Services accounts found. Trying Azure AI Foundry resources...${NC}"
    
    # Try Azure AI Foundry (might be under different resource type)
    # Assign at resource group level
    az role assignment create \
        --assignee "$IDENTITY_PRINCIPAL_ID" \
        --role "Cognitive Services User" \
        --scope "/subscriptions/$SUBSCRIPTION_ID/resourceGroups/$RESOURCE_GROUP" \
        --output none 2>/dev/null || echo -e "${YELLOW}Role may already exist${NC}"
else
    for RESOURCE_ID in $AI_RESOURCES; do
        echo -e "${YELLOW}Assigning role to: $RESOURCE_ID${NC}"
        az role assignment create \
            --assignee "$IDENTITY_PRINCIPAL_ID" \
            --role "Cognitive Services User" \
            --scope "$RESOURCE_ID" \
            --output none 2>/dev/null || echo -e "${YELLOW}Role may already exist${NC}"
    done
fi

echo -e "${GREEN}✓ Cognitive Services User role assigned${NC}"

# Step 3: Assign Azure AI Developer role (for AI Foundry)
echo -e "\n${YELLOW}Step 3: Assigning 'Azure AI Developer' role...${NC}"

az role assignment create \
    --assignee "$IDENTITY_PRINCIPAL_ID" \
    --role "Azure AI Developer" \
    --scope "/subscriptions/$SUBSCRIPTION_ID/resourceGroups/$RESOURCE_GROUP" \
    --output none 2>/dev/null || echo -e "${YELLOW}Role may already exist${NC}"

echo -e "${GREEN}✓ Azure AI Developer role assigned${NC}"

# Step 4: Assign Cognitive Services OpenAI User (if using OpenAI)
echo -e "\n${YELLOW}Step 4: Assigning 'Cognitive Services OpenAI User' role...${NC}"

az role assignment create \
    --assignee "$IDENTITY_PRINCIPAL_ID" \
    --role "Cognitive Services OpenAI User" \
    --scope "/subscriptions/$SUBSCRIPTION_ID/resourceGroups/$RESOURCE_GROUP" \
    --output none 2>/dev/null || echo -e "${YELLOW}Role may already exist${NC}"

echo -e "${GREEN}✓ Cognitive Services OpenAI User role assigned${NC}"

# Step 5: Verify role assignments
echo -e "\n${YELLOW}Step 5: Verifying role assignments...${NC}"

ROLES=$(az role assignment list \
    --assignee "$IDENTITY_PRINCIPAL_ID" \
    --query "[].{Role:roleDefinitionName, Scope:scope}" \
    --output table)

echo -e "${GREEN}Assigned roles:${NC}"
echo "$ROLES"

# Step 6: Restart the app to use new identity
echo -e "\n${YELLOW}Step 6: Restarting app to apply changes...${NC}"
az webapp restart --name "$APP_NAME" --resource-group "$RESOURCE_GROUP"

echo -e "${GREEN}✓ App restarted${NC}"

echo -e "\n${GREEN}========================================${NC}"
echo -e "${GREEN}Configuration Complete!${NC}"
echo -e "${GREEN}========================================${NC}"
echo -e "${YELLOW}App URL: ${GREEN}https://$APP_NAME.azurewebsites.net${NC}"
echo -e "\n${YELLOW}Wait 1-2 minutes for the app to fully start, then check:${NC}"
echo -e "curl https://$APP_NAME.azurewebsites.net/health"
echo -e "\n${YELLOW}To view logs:${NC}"
echo -e "az webapp log tail --name $APP_NAME --resource-group $RESOURCE_GROUP"
