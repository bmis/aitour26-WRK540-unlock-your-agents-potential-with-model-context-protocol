#!/bin/bash
# Rebuild and update Container App with new image

set -e

# Configuration
RESOURCE_GROUP="rg-zava-agent-wks-28102025"
ACR_NAME="acrzavaagent28102025"
CONTAINER_APP_NAME="ca-zava-agent"
IMAGE_NAME="zava-agent-service"
IMAGE_TAG="latest"

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${YELLOW}=========================================="
echo "Rebuild and Update Container App"
echo -e "==========================================${NC}"

# Get ACR login server
echo -e "${YELLOW}Step 1: Getting ACR details...${NC}"
ACR_LOGIN_SERVER=$(az acr show --name "$ACR_NAME" --resource-group "$RESOURCE_GROUP" --query loginServer -o tsv)
echo -e "${GREEN}✓ ACR: $ACR_LOGIN_SERVER${NC}"

# Build Docker image
echo -e "${YELLOW}Step 2: Building Docker image...${NC}"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
WORKSPACE_ROOT="$(cd "$SCRIPT_DIR/../../.." && pwd)"
cd "$WORKSPACE_ROOT"

docker build -f src/python/workshop/Dockerfile -t "$IMAGE_NAME:$IMAGE_TAG" .

if [ $? -ne 0 ]; then
    echo -e "${RED}✗ Docker build failed${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Image built successfully${NC}"

# Login to ACR
echo -e "${YELLOW}Step 3: Logging into ACR...${NC}"
az acr login --name "$ACR_NAME"
echo -e "${GREEN}✓ Logged in${NC}"

# Tag and push image
echo -e "${YELLOW}Step 4: Pushing image to ACR...${NC}"
docker tag "$IMAGE_NAME:$IMAGE_TAG" "$ACR_LOGIN_SERVER/$IMAGE_NAME:$IMAGE_TAG"
docker push "$ACR_LOGIN_SERVER/$IMAGE_NAME:$IMAGE_TAG"
echo -e "${GREEN}✓ Image pushed${NC}"

# Update Container App to pull new image with new revision
echo -e "${YELLOW}Step 5: Updating Container App with new image...${NC}"
REVISION_SUFFIX=$(date +%Y%m%d-%H%M%S)
az containerapp update \
    --name "$CONTAINER_APP_NAME" \
    --resource-group "$RESOURCE_GROUP" \
    --image "$ACR_LOGIN_SERVER/$IMAGE_NAME:$IMAGE_TAG" \
    --revision-suffix "$REVISION_SUFFIX" \
    --output none

echo -e "${GREEN}✓ Container App updated with new revision: $CONTAINER_APP_NAME--$REVISION_SUFFIX${NC}"

# Get the app URL
APP_URL=$(az containerapp show \
    --name "$CONTAINER_APP_NAME" \
    --resource-group "$RESOURCE_GROUP" \
    --query "properties.configuration.ingress.fqdn" -o tsv)

echo ""
echo -e "${GREEN}=========================================="
echo "✅ Update Complete!"
echo -e "==========================================${NC}"
echo -e "${GREEN}Container App URL: https://$APP_URL${NC}"
echo ""
echo "Test the application:"
echo "  curl https://$APP_URL/health"
echo ""
echo "View logs:"
echo "  az containerapp logs show --name $CONTAINER_APP_NAME --resource-group $RESOURCE_GROUP --follow"
echo ""
