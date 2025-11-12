#!/bin/bash
# Quick deployment script - simplified version
# Use this for fast updates after initial setup

set -e

# Configuration - EDIT THESE VALUES
RESOURCE_GROUP="rg-zava-agent-wks-28102025"
APP_NAME="webapp-zava-agent-wks-28102025"
ACR_NAME="acrzavaagent28102025"
IMAGE_NAME="zava-agent-service"
IMAGE_TAG="latest"

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${YELLOW}Quick redeployment starting...${NC}"

# Get ACR login server
ACR_LOGIN_SERVER=$(az acr show --name "$ACR_NAME" --resource-group "$RESOURCE_GROUP" --query loginServer -o tsv)

# Build and push
echo -e "${YELLOW}Building image...${NC}"

# Build from workspace root
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
WORKSPACE_ROOT="$(cd "$SCRIPT_DIR/../../.." && pwd)"
cd "$WORKSPACE_ROOT"

docker build -f src/python/workshop/Dockerfile -t "$IMAGE_NAME:$IMAGE_TAG" .

echo -e "${YELLOW}Logging into ACR...${NC}"
az acr login --name "$ACR_NAME"

echo -e "${YELLOW}Tagging and pushing...${NC}"
docker tag "$IMAGE_NAME:$IMAGE_TAG" "$ACR_LOGIN_SERVER/$IMAGE_NAME:$IMAGE_TAG"
docker push "$ACR_LOGIN_SERVER/$IMAGE_NAME:$IMAGE_TAG"

echo -e "${YELLOW}Restarting web app...${NC}"
az webapp restart --name "$APP_NAME" --resource-group "$RESOURCE_GROUP"

APP_URL=$(az webapp show --name "$APP_NAME" --resource-group "$RESOURCE_GROUP" --query defaultHostName -o tsv)
echo -e "${GREEN}✓ Deployment complete!${NC}"
echo -e "${GREEN}URL: https://$APP_URL${NC}"
