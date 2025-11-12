#!/bin/bash
# Deploy Tauron Agent with Voice Assistant to Azure Container Apps

set -e

echo "=========================================="
echo "Azure Container Apps Deployment Script"
echo "Voice Assistant with GPT Realtime API"
echo "=========================================="

# Configuration
RESOURCE_GROUP="${RESOURCE_GROUP:-rg-zava-agent-wks-28102025}"
LOCATION="${LOCATION:-polandcentral}"
ACR_NAME="${ACR_NAME:-acrzavaagent28102025}"
CONTAINER_APP_ENV="${CONTAINER_APP_ENV:-env-zava-agent}"
CONTAINER_APP_NAME="ca-tauron-agent"
IMAGE_NAME="zava-agent-service"
IMAGE_TAG="${IMAGE_TAG:-latest}"

# Voice Assistant Configuration
VOICELIVE_ENDPOINT="https://msagthack-aifoundry-rm7skdlxswyss.cognitiveservices.azure.com/openai/realtime?api-version=2024-10-01-preview&deployment=gpt-realtime"
VOICELIVE_MODEL="gpt-realtime"
VOICELIVE_VOICE="en-US-AvaNeural"

# Check required environment variables
echo "Step 1: Validating configuration..."

MISSING_VARS=()

if [ -z "$AZURE_VOICELIVE_API_KEY" ]; then
    MISSING_VARS+=("AZURE_VOICELIVE_API_KEY")
fi

if [ -z "$PROJECT_ENDPOINT" ]; then
    MISSING_VARS+=("PROJECT_ENDPOINT")
fi

if [ -z "$GPT_MODEL_DEPLOYMENT_NAME" ]; then
    echo "⚠️  Warning: GPT_MODEL_DEPLOYMENT_NAME not set, using default: gpt-4o-mini"
    GPT_MODEL="gpt-4o-mini"
else
    GPT_MODEL="$GPT_MODEL_DEPLOYMENT_NAME"
fi

if [ -z "$EMBEDDING_MODEL_DEPLOYMENT_NAME" ]; then
    echo "⚠️  Warning: EMBEDDING_MODEL_DEPLOYMENT_NAME not set, using default: text-embedding-3-small"
    EMBEDDING_MODEL="text-embedding-3-small"
else
    EMBEDDING_MODEL="$EMBEDDING_MODEL_DEPLOYMENT_NAME"
fi

if [ -z "$APPLICATIONINSIGHTS_CONNECTION_STRING" ]; then
    echo "⚠️  Warning: APPLICATIONINSIGHTS_CONNECTION_STRING not set"
    APPINSIGHTS_CS=""
else
    APPINSIGHTS_CS="$APPLICATIONINSIGHTS_CONNECTION_STRING"
fi

if [ ${#MISSING_VARS[@]} -ne 0 ]; then
    echo "❌ Error: Missing required environment variables:"
    for var in "${MISSING_VARS[@]}"; do
        echo "  - $var"
    done
    echo ""
    echo "Please set them before running this script:"
    echo "  export AZURE_VOICELIVE_API_KEY='your-api-key'"
    echo "  export PROJECT_ENDPOINT='your-project-endpoint'"
    exit 1
fi

echo "✓ Configuration validated"
echo "  Project Endpoint: $PROJECT_ENDPOINT"
echo "  GPT Model: $GPT_MODEL"
echo "  Embedding Model: $EMBEDDING_MODEL"
echo "  VoiceLive Endpoint: $VOICELIVE_ENDPOINT"

# Build and push Docker image
echo ""
echo "Step 2: Building and pushing Docker image..."
echo "  Image: $ACR_NAME.azurecr.io/$IMAGE_NAME:$IMAGE_TAG"

# Login to ACR
az acr login --name $ACR_NAME

# Build from workspace root (Dockerfile expects this)
cd /workspace

# Build and push
docker build -t "$ACR_NAME.azurecr.io/$IMAGE_NAME:$IMAGE_TAG" \
    -f src/python/workshop/Dockerfile \
    .

docker push "$ACR_NAME.azurecr.io/$IMAGE_NAME:$IMAGE_TAG"

# Return to workshop directory
cd -

echo "✓ Image pushed to ACR"

# Create or update Container Apps Environment
echo ""
echo "Step 3: Setting up Container Apps Environment..."
az containerapp env create \
    --name $CONTAINER_APP_ENV \
    --resource-group $RESOURCE_GROUP \
    --location $LOCATION \
    --logs-destination none \
    2>&1 | grep -E "(Creating|Created|exists)" || echo "✓ Environment ready"

# Check if Container App exists
APP_EXISTS=$(az containerapp show \
    --name $CONTAINER_APP_NAME \
    --resource-group $RESOURCE_GROUP \
    2>/dev/null && echo "true" || echo "false")

if [ "$APP_EXISTS" = "true" ]; then
    echo ""
    echo "Step 4: Updating existing Container App..."
    az containerapp update \
        --name $CONTAINER_APP_NAME \
        --resource-group $RESOURCE_GROUP \
        --image "$ACR_NAME.azurecr.io/$IMAGE_NAME:$IMAGE_TAG" \
        --set-env-vars \
            PROJECT_ENDPOINT="$PROJECT_ENDPOINT" \
            GPT_MODEL_DEPLOYMENT_NAME="$GPT_MODEL" \
            EMBEDDING_MODEL_DEPLOYMENT_NAME="$EMBEDDING_MODEL" \
            APPLICATIONINSIGHTS_CONNECTION_STRING="$APPINSIGHTS_CS" \
            AZURE_VOICELIVE_ENDPOINT="$VOICELIVE_ENDPOINT" \
            AZURE_VOICELIVE_API_KEY="$AZURE_VOICELIVE_API_KEY" \
            VOICELIVE_MODEL="$VOICELIVE_MODEL" \
            VOICELIVE_VOICE="$VOICELIVE_VOICE" \
            PORT="8000" \
            MCP_SERVER_PORT="8001"
    
    echo "✓ Container App updated"
else
    echo ""
    echo "Step 4: Creating new Container App..."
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
        --max-replicas 2 \
        --cpu 1.0 \
        --memory 2Gi \
        --system-assigned \
        --env-vars \
            PROJECT_ENDPOINT="$PROJECT_ENDPOINT" \
            GPT_MODEL_DEPLOYMENT_NAME="$GPT_MODEL" \
            EMBEDDING_MODEL_DEPLOYMENT_NAME="$EMBEDDING_MODEL" \
            APPLICATIONINSIGHTS_CONNECTION_STRING="$APPINSIGHTS_CS" \
            AZURE_VOICELIVE_ENDPOINT="$VOICELIVE_ENDPOINT" \
            AZURE_VOICELIVE_API_KEY="$AZURE_VOICELIVE_API_KEY" \
            VOICELIVE_MODEL="$VOICELIVE_MODEL" \
            VOICELIVE_VOICE="$VOICELIVE_VOICE" \
            PORT="8000" \
            MCP_SERVER_PORT="8001"
    
    echo "✓ Container App created"
    
    # Setup managed identity and permissions for new app
    echo ""
    echo "Step 5: Configuring managed identity..."
    
    IDENTITY_PRINCIPAL_ID=$(az containerapp show \
        --name $CONTAINER_APP_NAME \
        --resource-group $RESOURCE_GROUP \
        --query "identity.principalId" -o tsv)
    
    echo "  Principal ID: $IDENTITY_PRINCIPAL_ID"
    
    SUBSCRIPTION_ID=$(az account show --query id -o tsv)
    PROJECT_NAME="prj-zava-agent-wks-28102025"
    
    echo "  Assigning Azure AI roles..."
    
    az role assignment create \
        --role "Azure AI Developer" \
        --assignee-object-id "$IDENTITY_PRINCIPAL_ID" \
        --assignee-principal-type ServicePrincipal \
        --scope "/subscriptions/$SUBSCRIPTION_ID/resourceGroups/$RESOURCE_GROUP/providers/Microsoft.MachineLearningServices/workspaces/$PROJECT_NAME" \
        2>&1 | grep -v "already exists" || true
    
    az role assignment create \
        --role "Cognitive Services User" \
        --assignee-object-id "$IDENTITY_PRINCIPAL_ID" \
        --assignee-principal-type ServicePrincipal \
        --scope "/subscriptions/$SUBSCRIPTION_ID/resourceGroups/$RESOURCE_GROUP" \
        2>&1 | grep -v "already exists" || true
    
    az role assignment create \
        --role "Cognitive Services OpenAI User" \
        --assignee-object-id "$IDENTITY_PRINCIPAL_ID" \
        --assignee-principal-type ServicePrincipal \
        --scope "/subscriptions/$SUBSCRIPTION_ID/resourceGroups/$RESOURCE_GROUP" \
        2>&1 | grep -v "already exists" || true
    
    # Grant ACR pull access
    ACR_ID=$(az acr show --name $ACR_NAME --query id -o tsv)
    az role assignment create \
        --role "AcrPull" \
        --assignee-object-id "$IDENTITY_PRINCIPAL_ID" \
        --assignee-principal-type ServicePrincipal \
        --scope "$ACR_ID" \
        2>&1 | grep -v "already exists" || true
    
    echo "✓ Managed identity configured"
fi

# Get the app URL
APP_URL=$(az containerapp show \
    --name $CONTAINER_APP_NAME \
    --resource-group $RESOURCE_GROUP \
    --query "properties.configuration.ingress.fqdn" -o tsv)

echo ""
echo "=========================================="
echo "✅ Deployment Complete!"
echo "=========================================="
echo ""
echo "📱 Application URLs:"
echo "  Main App:       https://$APP_URL"
echo "  Health Check:   https://$APP_URL/health"
echo "  Voice Avatar:   https://$APP_URL/avatar"
echo "  Chat Interface: https://$APP_URL"
echo ""
echo "🔧 Management Commands:"
echo "  View logs:"
echo "    az containerapp logs show --name $CONTAINER_APP_NAME --resource-group $RESOURCE_GROUP --follow"
echo ""
echo "  Test health:"
echo "    curl https://$APP_URL/health"
echo ""
echo "  Restart app:"
echo "    az containerapp revision restart --name $CONTAINER_APP_NAME --resource-group $RESOURCE_GROUP"
echo ""
echo "🎤 Voice Assistant Features:"
echo "  - Real-time audio streaming via WebSocket"
echo "  - GPT Realtime API with deployment: gpt-realtime"
echo "  - Voice: $VOICELIVE_VOICE"
echo "  - Auto Voice Activity Detection (VAD)"
echo ""
