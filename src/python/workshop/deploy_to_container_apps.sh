#!/bin/bash
# Deploy Zava Agent to Azure Container Apps

set -e

echo "=========================================="
echo "Azure Container Apps Deployment Script"
echo "=========================================="

# Configuration
RESOURCE_GROUP="rg-zava-agent-wks-28102025"
LOCATION="polandcentral"
ACR_NAME="acrzavaagent28102025"
CONTAINER_APP_ENV="env-zava-agent"
CONTAINER_APP_NAME="ca-zava-agent"
IMAGE_NAME="zava-agent-service"
IMAGE_TAG="latest"

# Get Azure AI Project settings from existing App Service
echo "Step 1: Getting configuration from existing App Service..."
PROJECT_ENDPOINT=$(az webapp config appsettings list --name webapp-zava-agent-wks-28102025 --resource-group $RESOURCE_GROUP --query "[?name=='PROJECT_ENDPOINT'].value" -o tsv)
GPT_MODEL=$(az webapp config appsettings list --name webapp-zava-agent-wks-28102025 --resource-group $RESOURCE_GROUP --query "[?name=='GPT_MODEL_DEPLOYMENT_NAME'].value" -o tsv)
EMBEDDING_MODEL=$(az webapp config appsettings list --name webapp-zava-agent-wks-28102025 --resource-group $RESOURCE_GROUP --query "[?name=='EMBEDDING_MODEL_DEPLOYMENT_NAME'].value" -o tsv)
POSTGRES_URL=$(az webapp config appsettings list --name webapp-zava-agent-wks-28102025 --resource-group $RESOURCE_GROUP --query "[?name=='POSTGRES_URL'].value" -o tsv)
APPINSIGHTS_CS=$(az webapp config appsettings list --name webapp-zava-agent-wks-28102025 --resource-group $RESOURCE_GROUP --query "[?name=='APPLICATIONINSIGHTS_CONNECTION_STRING'].value" -o tsv)

echo "✓ Configuration retrieved"

# Build and push Docker image (reuse existing)
echo "Step 2: Image already in ACR: $ACR_NAME.azurecr.io/$IMAGE_NAME:$IMAGE_TAG"

# Create Container Apps Environment
echo "Step 3: Creating Container Apps Environment..."
az containerapp env create \
    --name $CONTAINER_APP_ENV \
    --resource-group $RESOURCE_GROUP \
    --location $LOCATION \
    --logs-destination none \
    2>&1 | grep -E "(Creating|Created|exists)" || echo "Environment may already exist"
    
echo "✓ Container Apps Environment ready"

# Create Container App with system-assigned identity
echo "Step 4: Creating Container App..."
az containerapp create \
    --name $CONTAINER_APP_NAME \
    --resource-group $RESOURCE_GROUP \
    --environment $CONTAINER_APP_ENV \
    --image "$ACR_NAME.azurecr.io/$IMAGE_NAME:$IMAGE_TAG" \
    --registry-server "$ACR_NAME.azurecr.io" \
    --registry-identity system \
    --target-port 8000 \
    --ingress external \
    --min-replicas 1 \
    --max-replicas 1 \
    --cpu 1.0 \
    --memory 2Gi \
    --system-assigned \
    --env-vars \
        PROJECT_ENDPOINT="$PROJECT_ENDPOINT" \
        GPT_MODEL_DEPLOYMENT_NAME="$GPT_MODEL" \
        EMBEDDING_MODEL_DEPLOYMENT_NAME="$EMBEDDING_MODEL" \
        POSTGRES_URL="$POSTGRES_URL" \
        APPLICATIONINSIGHTS_CONNECTION_STRING="$APPINSIGHTS_CS" \
        PORT="8000" \
        MCP_SERVER_PORT="8001" \
    2>&1

echo "✓ Container App created"

# Get the Container App's managed identity
echo "Step 5: Getting managed identity..."
IDENTITY_PRINCIPAL_ID=$(az containerapp show \
    --name $CONTAINER_APP_NAME \
    --resource-group $RESOURCE_GROUP \
    --query "identity.principalId" -o tsv)

echo "✓ Managed Identity Principal ID: $IDENTITY_PRINCIPAL_ID"

# Extract subscription ID and AI Foundry project name
SUBSCRIPTION_ID=$(az account show --query id -o tsv)
PROJECT_NAME="prj-zava-agent-wks-28102025"

# Assign Azure AI roles
echo "Step 6: Assigning Azure AI roles..."

echo "  - Azure AI Developer..."
az role assignment create \
    --role "Azure AI Developer" \
    --assignee-object-id "$IDENTITY_PRINCIPAL_ID" \
    --assignee-principal-type ServicePrincipal \
    --scope "/subscriptions/$SUBSCRIPTION_ID/resourceGroups/$RESOURCE_GROUP/providers/Microsoft.MachineLearningServices/workspaces/$PROJECT_NAME" \
    2>&1 | grep -v "already exists" || true

echo "  - Cognitive Services User..."
az role assignment create \
    --role "Cognitive Services User" \
    --assignee-object-id "$IDENTITY_PRINCIPAL_ID" \
    --assignee-principal-type ServicePrincipal \
    --scope "/subscriptions/$SUBSCRIPTION_ID/resourceGroups/$RESOURCE_GROUP" \
    2>&1 | grep -v "already exists" || true

echo "  - Cognitive Services OpenAI User..."
az role assignment create \
    --role "Cognitive Services OpenAI User" \
    --assignee-object-id "$IDENTITY_PRINCIPAL_ID" \
    --assignee-principal-type ServicePrincipal \
    --scope "/subscriptions/$SUBSCRIPTION_ID/resourceGroups/$RESOURCE_GROUP" \
    2>&1 | grep -v "already exists" || true

echo "✓ Role assignments complete"

# Grant ACR pull access
echo "Step 7: Granting ACR pull access..."
ACR_ID=$(az acr show --name $ACR_NAME --query id -o tsv)
az role assignment create \
    --role "AcrPull" \
    --assignee-object-id "$IDENTITY_PRINCIPAL_ID" \
    --assignee-principal-type ServicePrincipal \
    --scope "$ACR_ID" \
    2>&1 | grep -v "already exists" || true

echo "✓ ACR access granted"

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
echo "Test the application:"
echo "  curl https://$APP_URL/health"
echo ""
echo "View logs:"
echo "  az containerapp logs show --name $CONTAINER_APP_NAME --resource-group $RESOURCE_GROUP --follow"
echo ""

