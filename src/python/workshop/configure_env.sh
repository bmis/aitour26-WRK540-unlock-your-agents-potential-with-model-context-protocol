#!/bin/bash
# Configure environment variables for existing Azure Web App
# Run this to update configuration without rebuilding the container

set -e

# Configuration - must match deploy_to_azure.sh
RESOURCE_GROUP="rg-zava-agent-wks-28102025"
APP_NAME="webapp-zava-agent-wks-28102025"

# Environment variables - EDIT THESE
PROJECT_ENDPOINT="https://fdy-zava-agent-wks-28102025.services.ai.azure.com/api/projects/prj-zava-agent-wks-28102025"
GPT_MODEL_DEPLOYMENT_NAME="gpt-4o-mini"
EMBEDDING_MODEL_DEPLOYMENT_NAME="text-embedding-3-small"
APPLICATIONINSIGHTS_CONNECTION_STRING="InstrumentationKey=d2a937a9-4559-47b6-bb5d-db8aedbf22b6;IngestionEndpoint=https://polandcentral-0.in.applicationinsights.azure.com/;LiveEndpoint=https://polandcentral.livediagnostics.monitor.azure.com/;ApplicationId=244f94b3-e9d2-43e1-b3ed-082d93451e4e"
POSTGRES_URL="postgresql://store_manager:YourPassword@your-postgres-server.postgres.database.azure.com:5432/zava"

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${GREEN}Configuring environment variables for $APP_NAME...${NC}"

# Check if PostgreSQL URL is configured
if [[ "$POSTGRES_URL" == *"YourPassword"* ]] || [[ "$POSTGRES_URL" == *"your-postgres-server"* ]]; then
    echo -e "\n${RED}⚠️  WARNING: PostgreSQL is not configured!${NC}"
    echo -e "${YELLOW}Please edit this script and update POSTGRES_URL variable.${NC}"
    echo -e "\n${YELLOW}Do you want to continue anyway? (y/N)${NC}"
    read -r response
    if [[ ! "$response" =~ ^[Yy]$ ]]; then
        echo -e "${RED}Configuration cancelled.${NC}"
        exit 1
    fi
fi

az webapp config appsettings set \
    --name "$APP_NAME" \
    --resource-group "$RESOURCE_GROUP" \
    --settings \
        PROJECT_ENDPOINT="$PROJECT_ENDPOINT" \
        GPT_MODEL_DEPLOYMENT_NAME="$GPT_MODEL_DEPLOYMENT_NAME" \
        EMBEDDING_MODEL_DEPLOYMENT_NAME="$EMBEDDING_MODEL_DEPLOYMENT_NAME" \
        APPLICATIONINSIGHTS_CONNECTION_STRING="$APPLICATIONINSIGHTS_CONNECTION_STRING" \
        POSTGRES_URL="$POSTGRES_URL" \
        DISABLE_DEV_TUNNEL=true \
        SCM_DO_BUILD_DURING_DEPLOYMENT=true \
        WEBSITES_PORT=8000 \
        PORT=8000 \
        > /dev/null

echo -e "${GREEN}✓ Environment variables configured${NC}"

# Restart app
echo -e "\n${YELLOW}Restarting Web App...${NC}"
az webapp restart --name "$APP_NAME" --resource-group "$RESOURCE_GROUP"

echo -e "${GREEN}✓ Configuration complete!${NC}"
echo -e "\nApp URL: https://$APP_NAME.azurewebsites.net"
