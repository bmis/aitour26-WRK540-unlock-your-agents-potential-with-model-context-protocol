#!/bin/bash
# Deploy Web Application to Azure App Service as Container
# 
# This script builds a Docker image and deploys it to Azure App Service
# 
# Prerequisites:
# - Azure CLI installed and logged in (az login)
# - Docker installed and running
# - Azure Container Registry created or Docker Hub account
# - Proper permissions to create/manage Azure resources

set -e

# Configuration
RESOURCE_GROUP="rg-zava-agent-wks-28102025"
APP_NAME="webapp-zava-agent-wks-28102025"
LOCATION="polandcentral"
ACR_NAME="acrzavaagent28102025"  # Azure Container Registry name (must be globally unique)
IMAGE_NAME="zava-agent-service"
IMAGE_TAG="latest"

# Environment variables to configure
PROJECT_ENDPOINT="https://fdy-zava-agent-wks-28102025.services.ai.azure.com/api/projects/prj-zava-agent-wks-28102025"
GPT_MODEL_DEPLOYMENT_NAME="gpt-4o-mini"
EMBEDDING_MODEL_DEPLOYMENT_NAME="text-embedding-3-small"
APPLICATIONINSIGHTS_CONNECTION_STRING="InstrumentationKey=d2a937a9-4559-47b6-bb5d-db8aedbf22b6;IngestionEndpoint=https://polandcentral-0.in.applicationinsights.azure.com/;LiveEndpoint=https://polandcentral.livediagnostics.monitor.azure.com/;ApplicationId=244f94b3-e9d2-43e1-b3ed-082d93451e4e"

# MCP Server URL (deployed separately)
MCP_SERVER_URL="https://mcp-zava-agent-wks-28102025.azurewebsites.net/mcp"

# PostgreSQL Configuration - EDIT THESE VALUES BEFORE DEPLOYING
# Format: postgresql://username:password@hostname:port/database
# PostgreSQL Configuration - EDIT THESE VALUES BEFORE DEPLOYING
# Format: postgresql://username:password@hostname:port/database
# 
# To find your PostgreSQL server:
# az postgres flexible-server list --resource-group rg-zava-agent-wks-28102025
# 
# Example:
# POSTGRES_URL="postgresql://store_manager:MySecurePassword123!@pg-zava-wks.postgres.database.azure.com:5432/zava"
#
POSTGRES_URL="postgresql://azureuser:unDrY2Hg7kL3!@pg-zava-agent-wks-28102025.postgres.database.azure.com:5432/zava?sslmode=require"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Azure App Service Deployment Script${NC}"
echo -e "${GREEN}========================================${NC}"

# Check if PostgreSQL URL is configured
if [[ "$POSTGRES_URL" == *"YourPassword"* ]] || [[ "$POSTGRES_URL" == *"your-postgres-server"* ]]; then
    echo -e "\n${RED}⚠️  WARNING: PostgreSQL is not configured!${NC}"
    echo -e "${YELLOW}Please edit this script and update POSTGRES_URL variable with your Azure PostgreSQL connection string.${NC}"
    echo -e "${YELLOW}Format: postgresql://username:password@hostname.postgres.database.azure.com:5432/database${NC}"
    echo -e "\n${YELLOW}Do you want to continue anyway? (y/N)${NC}"
    read -r response
    if [[ ! "$response" =~ ^[Yy]$ ]]; then
        echo -e "${RED}Deployment cancelled.${NC}"
        exit 1
    fi
fi

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check prerequisites
echo -e "\n${YELLOW}Checking prerequisites...${NC}"
if ! command_exists az; then
    echo -e "${RED}Error: Azure CLI is not installed. Please install it first.${NC}"
    exit 1
fi

if ! command_exists docker; then
    echo -e "${RED}Error: Docker is not installed. Please install it first.${NC}"
    exit 1
fi

# Check if logged in to Azure
echo -e "${YELLOW}Checking Azure login status...${NC}"
if ! az account show &>/dev/null; then
    echo -e "${RED}Error: Not logged in to Azure. Please run 'az login' first.${NC}"
    exit 1
fi

echo -e "${GREEN}✓ All prerequisites met${NC}"

# Step 1: Create Azure Container Registry if it doesn't exist
echo -e "\n${YELLOW}Step 1: Checking Azure Container Registry...${NC}"
if ! az acr show --name "$ACR_NAME" --resource-group "$RESOURCE_GROUP" &>/dev/null; then
    echo -e "${YELLOW}Creating Azure Container Registry: $ACR_NAME${NC}"
    az acr create \
        --resource-group "$RESOURCE_GROUP" \
        --name "$ACR_NAME" \
        --sku Basic \
        --admin-enabled true \
        --location "$LOCATION"
    echo -e "${GREEN}✓ Container Registry created${NC}"
else
    echo -e "${GREEN}✓ Container Registry already exists${NC}"
fi

# Get ACR login server
ACR_LOGIN_SERVER=$(az acr show --name "$ACR_NAME" --resource-group "$RESOURCE_GROUP" --query loginServer -o tsv)
echo -e "${GREEN}ACR Login Server: $ACR_LOGIN_SERVER${NC}"

# Step 2: Build Docker image
echo -e "\n${YELLOW}Step 2: Building Docker image...${NC}"

# We need to build from workspace root because Dockerfile needs access to:
# - requirements.lock.txt (in root)
# - src/python/workshop/ (workshop app)
# - src/python/mcp_server/ (MCP server)
# - src/shared/ (instructions, scripts)

# Get the workspace root (3 levels up from this script)
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
WORKSPACE_ROOT="$(cd "$SCRIPT_DIR/../../.." && pwd)"

echo -e "${GREEN}Building from workspace root: $WORKSPACE_ROOT${NC}"
cd "$WORKSPACE_ROOT"

# Build the image with Dockerfile from workshop directory
docker build -f src/python/workshop/Dockerfile -t "$IMAGE_NAME:$IMAGE_TAG" .

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Docker image built successfully${NC}"
else
    echo -e "${RED}Error: Docker build failed${NC}"
    exit 1
fi

# Step 3: Tag and push image to ACR
echo -e "\n${YELLOW}Step 3: Pushing image to Azure Container Registry...${NC}"

# Login to ACR
az acr login --name "$ACR_NAME"

# Tag the image
docker tag "$IMAGE_NAME:$IMAGE_TAG" "$ACR_LOGIN_SERVER/$IMAGE_NAME:$IMAGE_TAG"

# Push to ACR
docker push "$ACR_LOGIN_SERVER/$IMAGE_NAME:$IMAGE_TAG"

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Image pushed to ACR successfully${NC}"
else
    echo -e "${RED}Error: Failed to push image to ACR${NC}"
    exit 1
fi

# Step 4: Create App Service Plan if it doesn't exist
echo -e "\n${YELLOW}Step 4: Checking App Service Plan...${NC}"
APP_SERVICE_PLAN="${APP_NAME}-plan"

if ! az appservice plan show --name "$APP_SERVICE_PLAN" --resource-group "$RESOURCE_GROUP" &>/dev/null; then
    echo -e "${YELLOW}Creating App Service Plan: $APP_SERVICE_PLAN${NC}"
    az appservice plan create \
        --name "$APP_SERVICE_PLAN" \
        --resource-group "$RESOURCE_GROUP" \
        --location "$LOCATION" \
        --is-linux \
        --sku B1
    echo -e "${GREEN}✓ App Service Plan created${NC}"
else
    echo -e "${GREEN}✓ App Service Plan already exists${NC}"
fi

# Step 5: Create Web App
echo -e "\n${YELLOW}Step 5: Creating/Updating Web App...${NC}"

# Get ACR credentials
ACR_USERNAME=$(az acr credential show --name "$ACR_NAME" --query username -o tsv)
ACR_PASSWORD=$(az acr credential show --name "$ACR_NAME" --query "passwords[0].value" -o tsv)

# Create or update the web app
if ! az webapp show --name "$APP_NAME" --resource-group "$RESOURCE_GROUP" &>/dev/null; then
    echo -e "${YELLOW}Creating Web App: $APP_NAME${NC}"
    az webapp create \
        --name "$APP_NAME" \
        --resource-group "$RESOURCE_GROUP" \
        --plan "$APP_SERVICE_PLAN" \
        --deployment-container-image-name "$ACR_LOGIN_SERVER/$IMAGE_NAME:$IMAGE_TAG"
    
    # Configure container registry credentials
    az webapp config container set \
        --name "$APP_NAME" \
        --resource-group "$RESOURCE_GROUP" \
        --docker-custom-image-name "$ACR_LOGIN_SERVER/$IMAGE_NAME:$IMAGE_TAG" \
        --docker-registry-server-url "https://$ACR_LOGIN_SERVER" \
        --docker-registry-server-user "$ACR_USERNAME" \
        --docker-registry-server-password "$ACR_PASSWORD"
    
    echo -e "${GREEN}✓ Web App created${NC}"
else
    echo -e "${YELLOW}Updating existing Web App: $APP_NAME${NC}"
    az webapp config container set \
        --name "$APP_NAME" \
        --resource-group "$RESOURCE_GROUP" \
        --docker-custom-image-name "$ACR_LOGIN_SERVER/$IMAGE_NAME:$IMAGE_TAG" \
        --docker-registry-server-url "https://$ACR_LOGIN_SERVER" \
        --docker-registry-server-user "$ACR_USERNAME" \
        --docker-registry-server-password "$ACR_PASSWORD"
    echo -e "${GREEN}✓ Web App updated${NC}"
fi

# Step 6: Configure App Settings
echo -e "\n${YELLOW}Step 6: Configuring application settings...${NC}"

az webapp config appsettings set \
    --name "$APP_NAME" \
    --resource-group "$RESOURCE_GROUP" \
    --settings \
        PROJECT_ENDPOINT="$PROJECT_ENDPOINT" \
        GPT_MODEL_DEPLOYMENT_NAME="$GPT_MODEL_DEPLOYMENT_NAME" \
        EMBEDDING_MODEL_DEPLOYMENT_NAME="$EMBEDDING_MODEL_DEPLOYMENT_NAME" \
        APPLICATIONINSIGHTS_CONNECTION_STRING="$APPLICATIONINSIGHTS_CONNECTION_STRING" \
        POSTGRES_URL="$POSTGRES_URL" \
        MCP_SERVER_URL="$MCP_SERVER_URL" \
        DISABLE_DEV_TUNNEL=true \
        SCM_DO_BUILD_DURING_DEPLOYMENT=true \
        WEBSITES_PORT=8000 \
        PORT=8000

echo -e "${GREEN}✓ Application settings configured${NC}"

# Step 7: Enable continuous deployment (optional)
echo -e "\n${YELLOW}Step 7: Enabling container continuous deployment...${NC}"
az webapp deployment container config \
    --name "$APP_NAME" \
    --resource-group "$RESOURCE_GROUP" \
    --enable-cd true

echo -e "${GREEN}✓ Continuous deployment enabled${NC}"

# Step 8: Restart the web app
echo -e "\n${YELLOW}Step 8: Restarting Web App...${NC}"
az webapp restart \
    --name "$APP_NAME" \
    --resource-group "$RESOURCE_GROUP"

echo -e "${GREEN}✓ Web App restarted${NC}"

# Get the app URL
APP_URL=$(az webapp show --name "$APP_NAME" --resource-group "$RESOURCE_GROUP" --query defaultHostName -o tsv)

echo -e "\n${GREEN}========================================${NC}"
echo -e "${GREEN}Deployment completed successfully!${NC}"
echo -e "${GREEN}========================================${NC}"
echo -e "${YELLOW}Web App URL: ${GREEN}https://$APP_URL${NC}"
echo -e "${YELLOW}Health Check: ${GREEN}https://$APP_URL/health${NC}"
echo -e "\n${YELLOW}To view logs, run:${NC}"
echo -e "az webapp log tail --name $APP_NAME --resource-group $RESOURCE_GROUP"
echo -e "\n${YELLOW}To redeploy after changes:${NC}"
echo -e "1. Rebuild the image: docker build -t $IMAGE_NAME:$IMAGE_TAG ."
echo -e "2. Tag: docker tag $IMAGE_NAME:$IMAGE_TAG $ACR_LOGIN_SERVER/$IMAGE_NAME:$IMAGE_TAG"
echo -e "3. Push: docker push $ACR_LOGIN_SERVER/$IMAGE_NAME:$IMAGE_TAG"
echo -e "4. Restart: az webapp restart --name $APP_NAME --resource-group $RESOURCE_GROUP"
