#!/bin/bash
# Deploy MCP Server to Azure App Service as Container

set -e

# Configuration
RESOURCE_GROUP="rg-zava-agent-wks-28102025"
MCP_APP_NAME="mcp-zava-agent-wks-28102025"
LOCATION="polandcentral"
ACR_NAME="acrzavaagent28102025"
IMAGE_NAME="zava-mcp-server"
IMAGE_TAG="latest"

# Environment variables
PROJECT_ENDPOINT="https://fdy-zava-agent-wks-28102025.services.ai.azure.com/api/projects/prj-zava-agent-wks-28102025"
EMBEDDING_MODEL_DEPLOYMENT_NAME="text-embedding-3-small"
APPLICATIONINSIGHTS_CONNECTION_STRING="InstrumentationKey=d2a937a9-4559-47b6-bb5d-db8aedbf22b6;IngestionEndpoint=https://polandcentral-0.in.applicationinsights.azure.com/;LiveEndpoint=https://polandcentral.livediagnostics.monitor.azure.com/;ApplicationId=244f94b3-e9d2-43e1-b3ed-082d93451e4e"
POSTGRES_URL="postgresql://azureuser:unDrY2Hg7kL3!@pg-zava-agent-wks-28102025.postgres.database.azure.com:5432/zava?sslmode=require"

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}MCP Server Deployment to Azure${NC}"
echo -e "${GREEN}========================================${NC}"

# Get workspace root
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
WORKSPACE_ROOT="$(cd "$SCRIPT_DIR/../../.." && pwd)"

echo -e "\n${YELLOW}Step 1: Building MCP Server Docker image...${NC}"
cd "$WORKSPACE_ROOT"
docker build -f src/python/mcp_server/Dockerfile -t "$IMAGE_NAME:$IMAGE_TAG" .
echo -e "${GREEN}✓ Docker image built${NC}"

echo -e "\n${YELLOW}Step 2: Logging in to ACR...${NC}"
az acr login --name "$ACR_NAME"

echo -e "\n${YELLOW}Step 3: Tagging and pushing image...${NC}"
ACR_LOGIN_SERVER=$(az acr show --name "$ACR_NAME" --resource-group "$RESOURCE_GROUP" --query loginServer -o tsv)
docker tag "$IMAGE_NAME:$IMAGE_TAG" "$ACR_LOGIN_SERVER/$IMAGE_NAME:$IMAGE_TAG"
docker push "$ACR_LOGIN_SERVER/$IMAGE_NAME:$IMAGE_TAG"
echo -e "${GREEN}✓ Image pushed to ACR${NC}"

echo -e "\n${YELLOW}Step 4: Creating App Service Plan for MCP Server...${NC}"
MCP_APP_SERVICE_PLAN="${MCP_APP_NAME}-plan"
if ! az appservice plan show --name "$MCP_APP_SERVICE_PLAN" --resource-group "$RESOURCE_GROUP" &>/dev/null; then
    az appservice plan create \
        --name "$MCP_APP_SERVICE_PLAN" \
        --resource-group "$RESOURCE_GROUP" \
        --location "$LOCATION" \
        --is-linux \
        --sku B1
    echo -e "${GREEN}✓ App Service Plan created${NC}"
else
    echo -e "${GREEN}✓ App Service Plan already exists${NC}"
fi

echo -e "\n${YELLOW}Step 5: Creating/Updating MCP Web App...${NC}"
ACR_USERNAME=$(az acr credential show --name "$ACR_NAME" --query username -o tsv)
ACR_PASSWORD=$(az acr credential show --name "$ACR_NAME" --query "passwords[0].value" -o tsv)

if ! az webapp show --name "$MCP_APP_NAME" --resource-group "$RESOURCE_GROUP" &>/dev/null; then
    az webapp create \
        --name "$MCP_APP_NAME" \
        --resource-group "$RESOURCE_GROUP" \
        --plan "$MCP_APP_SERVICE_PLAN" \
        --deployment-container-image-name "$ACR_LOGIN_SERVER/$IMAGE_NAME:$IMAGE_TAG"
    
    az webapp config container set \
        --name "$MCP_APP_NAME" \
        --resource-group "$RESOURCE_GROUP" \
        --docker-custom-image-name "$ACR_LOGIN_SERVER/$IMAGE_NAME:$IMAGE_TAG" \
        --docker-registry-server-url "https://$ACR_LOGIN_SERVER" \
        --docker-registry-server-user "$ACR_USERNAME" \
        --docker-registry-server-password "$ACR_PASSWORD"
    
    echo -e "${GREEN}✓ MCP Web App created${NC}"
else
    az webapp config container set \
        --name "$MCP_APP_NAME" \
        --resource-group "$RESOURCE_GROUP" \
        --docker-custom-image-name "$ACR_LOGIN_SERVER/$IMAGE_NAME:$IMAGE_TAG" \
        --docker-registry-server-url "https://$ACR_LOGIN_SERVER" \
        --docker-registry-server-user "$ACR_USERNAME" \
        --docker-registry-server-password "$ACR_PASSWORD"
    echo -e "${GREEN}✓ MCP Web App updated${NC}"
fi

echo -e "\n${YELLOW}Step 6: Configuring MCP app settings...${NC}"
az webapp config appsettings set \
    --name "$MCP_APP_NAME" \
    --resource-group "$RESOURCE_GROUP" \
    --settings \
        PROJECT_ENDPOINT="$PROJECT_ENDPOINT" \
        EMBEDDING_MODEL_DEPLOYMENT_NAME="$EMBEDDING_MODEL_DEPLOYMENT_NAME" \
        APPLICATIONINSIGHTS_CONNECTION_STRING="$APPLICATIONINSIGHTS_CONNECTION_STRING" \
        POSTGRES_URL="$POSTGRES_URL" \
        WEBSITES_PORT=8001 \
        PORT=8001
echo -e "${GREEN}✓ MCP app settings configured${NC}"

echo -e "\n${YELLOW}Step 7: Enabling Managed Identity for MCP...${NC}"
az webapp identity assign \
    --name "$MCP_APP_NAME" \
    --resource-group "$RESOURCE_GROUP"
echo -e "${GREEN}✓ Managed Identity enabled${NC}"

echo -e "\n${YELLOW}Step 8: Restarting MCP Web App...${NC}"
az webapp restart \
    --name "$MCP_APP_NAME" \
    --resource-group "$RESOURCE_GROUP"
echo -e "${GREEN}✓ MCP Web App restarted${NC}"

MCP_URL=$(az webapp show --name "$MCP_APP_NAME" --resource-group "$RESOURCE_GROUP" --query defaultHostName -o tsv)

echo -e "\n${GREEN}========================================${NC}"
echo -e "${GREEN}MCP Server Deployment Complete!${NC}"
echo -e "${GREEN}========================================${NC}"
echo -e "${YELLOW}MCP Server URL: ${GREEN}https://$MCP_URL${NC}"
echo -e "${YELLOW}MCP Endpoint: ${GREEN}https://$MCP_URL/mcp${NC}"
echo -e "\n${YELLOW}Next: Update main app to use MCP URL:${NC}"
echo -e "export MCP_SERVER_URL=https://$MCP_URL/mcp"
