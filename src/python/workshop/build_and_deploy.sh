#!/bin/bash
# Build Docker image and deploy to Azure Container Apps

set -e

echo "=========================================="
echo "Build and Deploy Zava Agent"
echo "=========================================="

# Configuration
RESOURCE_GROUP="rg-zava-agent-wks-28102025"
ACR_NAME="acrzavaagent28102025"
CONTAINER_APP_NAME="ca-zava-agent"
IMAGE_NAME="zava-agent-service"
IMAGE_TAG="latest"

# Change to workspace root
cd /workspace

echo "Step 1: Building Docker image..."
docker build -f src/python/workshop/Dockerfile -t $IMAGE_NAME:$IMAGE_TAG .
echo "✓ Docker image built successfully"

echo "Step 2: Logging in to Azure Container Registry..."
az acr login --name $ACR_NAME
echo "✓ Logged in to ACR"

echo "Step 3: Tagging image for ACR..."
docker tag $IMAGE_NAME:$IMAGE_TAG $ACR_NAME.azurecr.io/$IMAGE_NAME:$IMAGE_TAG
echo "✓ Image tagged"

echo "Step 4: Pushing image to ACR..."
docker push $ACR_NAME.azurecr.io/$IMAGE_NAME:$IMAGE_TAG
echo "✓ Image pushed to ACR"

echo "Step 5: Updating Container App..."
az containerapp update \
    --name $CONTAINER_APP_NAME \
    --resource-group $RESOURCE_GROUP \
    --image "$ACR_NAME.azurecr.io/$IMAGE_NAME:$IMAGE_TAG"
echo "✓ Container App updated"

# Get the app URL
APP_URL=$(az containerapp show \
    --name $CONTAINER_APP_NAME \
    --resource-group $RESOURCE_GROUP \
    --query "properties.configuration.ingress.fqdn" -o tsv)

echo ""
echo "=========================================="
echo "✅ Deployment Complete!"
echo "=========================================="
echo "Container App URL: https://$APP_URL"
echo ""
echo "Test the RLS users endpoint:"
echo "  curl https://$APP_URL/agent/rls-users"
echo ""
echo "View logs:"
echo "  az containerapp logs show --name $CONTAINER_APP_NAME --resource-group $RESOURCE_GROUP --follow"
echo ""
