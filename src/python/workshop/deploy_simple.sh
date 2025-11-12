#!/bin/bash
# Simplified deployment script for Container App with Voice Assistant
# Requires only essential environment variables

set -e

echo "=========================================="
echo "Tauron Agent - Container App Deployment"
echo "With Voice Assistant (GPT Realtime API)"
echo "=========================================="
echo ""

# Configuration
RESOURCE_GROUP="${RESOURCE_GROUP:-rg-zava-agent-wks-28102025}"
LOCATION="${LOCATION:-polandcentral}"
ACR_NAME="${ACR_NAME:-acrzavaagent28102025}"
CONTAINER_APP_ENV="${CONTAINER_APP_ENV:-env-zava-agent}"
CONTAINER_APP_NAME="ca-tauron-agent"
IMAGE_NAME="tauron-agent-service"
# Generate tag with today's date and avatar info
TODAY=$(date +%Y%m%d)
IMAGE_TAG="${IMAGE_TAG:-${TODAY}-avatar}"

# Voice Assistant Configuration
VOICELIVE_ENDPOINT="https://msagthack-aifoundry-rm7skdlxswyss.cognitiveservices.azure.com/openai/realtime?api-version=2024-10-01-preview&deployment=gpt-realtime"
VOICELIVE_MODEL="gpt-realtime"
VOICELIVE_VOICE="en-US-AvaNeural"

# Validate required variables
echo "📋 Step 1: Validating required environment variables..."
echo ""

REQUIRED_VARS=(
    "AZURE_VOICELIVE_API_KEY"
    "PROJECT_ENDPOINT"
)

MISSING_VARS=()
for var in "${REQUIRED_VARS[@]}"; do
    if [ -z "${!var}" ]; then
        MISSING_VARS+=("$var")
    fi
done

if [ ${#MISSING_VARS[@]} -ne 0 ]; then
    echo "❌ Missing required environment variables:"
    for var in "${MISSING_VARS[@]}"; do
        echo "   • $var"
    done
    echo ""
    echo "💡 Set them with:"
    echo "   export AZURE_VOICELIVE_API_KEY='your-api-key'"
    echo "   export PROJECT_ENDPOINT='https://your-foundry.services.ai.azure.com/api/projects/your-project'"
    echo ""
    echo "📝 Optional variables (with defaults):"
    echo "   export GPT_MODEL_DEPLOYMENT_NAME='gpt-4o-mini'"
    echo "   export EMBEDDING_MODEL_DEPLOYMENT_NAME='text-embedding-3-small'"
    echo ""
    echo "💡 Or use source .env.deploy if you have environment file"
    exit 1
fi

# Set defaults for optional variables
GPT_MODEL="${GPT_MODEL_DEPLOYMENT_NAME:-gpt-4o-mini}"
EMBEDDING_MODEL="${EMBEDDING_MODEL_DEPLOYMENT_NAME:-text-embedding-3-small}"

echo "✅ Configuration validated:"
echo "   • Project Endpoint: $PROJECT_ENDPOINT"
echo "   • GPT Model: $GPT_MODEL"
echo "   • Embedding Model: $EMBEDDING_MODEL"
echo "   • VoiceLive Endpoint: $VOICELIVE_ENDPOINT"
echo "   • VoiceLive Model: $VOICELIVE_MODEL"
echo "   • Voice: $VOICELIVE_VOICE"
echo ""

# Build and push Docker image
echo "🐳 Step 2: Building Docker image..."
echo "   Image: $ACR_NAME.azurecr.io/$IMAGE_NAME:$IMAGE_TAG"
echo ""

# Login to ACR
echo "   Logging in to ACR..."
az acr login --name $ACR_NAME

# Build from workspace root
echo "   Building image (this may take a few minutes)..."
cd /workspace

docker build \
    -t "$ACR_NAME.azurecr.io/$IMAGE_NAME:$IMAGE_TAG" \
    -f src/python/workshop/Dockerfile \
    . \
    --quiet

echo "   Pushing to ACR..."
docker push "$ACR_NAME.azurecr.io/$IMAGE_NAME:$IMAGE_TAG" --quiet

cd - > /dev/null

echo "✅ Docker image ready"
echo ""

# Create or update Container App Environment
echo "☁️  Step 3: Setting up Container Apps Environment..."
az containerapp env show \
    --name $CONTAINER_APP_ENV \
    --resource-group $RESOURCE_GROUP \
    > /dev/null 2>&1 && echo "   Environment exists" || {
    echo "   Creating environment..."
    az containerapp env create \
        --name $CONTAINER_APP_ENV \
        --resource-group $RESOURCE_GROUP \
        --location $LOCATION \
        --logs-destination none \
        > /dev/null
}
echo "✅ Environment ready"
echo ""

# Check if Container App exists
APP_EXISTS=$(az containerapp show \
    --name $CONTAINER_APP_NAME \
    --resource-group $RESOURCE_GROUP \
    > /dev/null 2>&1 && echo "true" || echo "false")

if [ "$APP_EXISTS" = "true" ]; then
    echo "🔄 Step 4: Updating Container App..."
    
    az containerapp update \
        --name $CONTAINER_APP_NAME \
        --resource-group $RESOURCE_GROUP \
        --image "$ACR_NAME.azurecr.io/$IMAGE_NAME:$IMAGE_TAG" \
        --set-env-vars \
            PROJECT_ENDPOINT="$PROJECT_ENDPOINT" \
            GPT_MODEL_DEPLOYMENT_NAME="$GPT_MODEL" \
            EMBEDDING_MODEL_DEPLOYMENT_NAME="$EMBEDDING_MODEL" \
            AZURE_VOICELIVE_ENDPOINT="$VOICELIVE_ENDPOINT" \
            AZURE_VOICELIVE_API_KEY="$AZURE_VOICELIVE_API_KEY" \
            VOICELIVE_MODEL="$VOICELIVE_MODEL" \
            VOICELIVE_VOICE="$VOICELIVE_VOICE" \
            PORT="8000" \
            MCP_SERVER_PORT="8001" \
        > /dev/null
    
    echo "✅ Container App updated"
else
    echo "🆕 Step 4: Creating Container App..."
    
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
            AZURE_VOICELIVE_ENDPOINT="$VOICELIVE_ENDPOINT" \
            AZURE_VOICELIVE_API_KEY="$AZURE_VOICELIVE_API_KEY" \
            VOICELIVE_MODEL="$VOICELIVE_MODEL" \
            VOICELIVE_VOICE="$VOICELIVE_VOICE" \
            PORT="8000" \
            MCP_SERVER_PORT="8001" \
        > /dev/null
    
    echo "✅ Container App created"
    echo ""
    
    # Setup managed identity for new app
    echo "🔐 Step 5: Configuring managed identity..."
    
    IDENTITY_PRINCIPAL_ID=$(az containerapp show \
        --name $CONTAINER_APP_NAME \
        --resource-group $RESOURCE_GROUP \
        --query "identity.principalId" -o tsv)
    
    echo "   Principal ID: $IDENTITY_PRINCIPAL_ID"
    
    SUBSCRIPTION_ID=$(az account show --query id -o tsv)
    
    # Extract project name from endpoint
    PROJECT_NAME=$(echo $PROJECT_ENDPOINT | grep -oP 'projects/\K[^/]+' || echo "prj-zava-agent-wks-28102025")
    
    echo "   Assigning Azure AI Developer role..."
    az role assignment create \
        --role "Azure AI Developer" \
        --assignee-object-id "$IDENTITY_PRINCIPAL_ID" \
        --assignee-principal-type ServicePrincipal \
        --scope "/subscriptions/$SUBSCRIPTION_ID/resourceGroups/$RESOURCE_GROUP" \
        > /dev/null 2>&1 || true
    
    echo "   Assigning Cognitive Services roles..."
    az role assignment create \
        --role "Cognitive Services User" \
        --assignee-object-id "$IDENTITY_PRINCIPAL_ID" \
        --assignee-principal-type ServicePrincipal \
        --scope "/subscriptions/$SUBSCRIPTION_ID/resourceGroups/$RESOURCE_GROUP" \
        > /dev/null 2>&1 || true
    
    az role assignment create \
        --role "Cognitive Services OpenAI User" \
        --assignee-object-id "$IDENTITY_PRINCIPAL_ID" \
        --assignee-principal-type ServicePrincipal \
        --scope "/subscriptions/$SUBSCRIPTION_ID/resourceGroups/$RESOURCE_GROUP" \
        > /dev/null 2>&1 || true
    
    echo "   Assigning ACR Pull role..."
    ACR_ID=$(az acr show --name $ACR_NAME --query id -o tsv)
    az role assignment create \
        --role "AcrPull" \
        --assignee-object-id "$IDENTITY_PRINCIPAL_ID" \
        --assignee-principal-type ServicePrincipal \
        --scope "$ACR_ID" \
        > /dev/null 2>&1 || true
    
    echo "✅ Managed identity configured"
fi

# Get app URL
echo ""
echo "🌐 Getting application URL..."
APP_URL=$(az containerapp show \
    --name $CONTAINER_APP_NAME \
    --resource-group $RESOURCE_GROUP \
    --query "properties.configuration.ingress.fqdn" -o tsv)

echo ""
echo "=========================================="
echo "✅ Deployment Complete!"
echo "=========================================="
echo ""
echo "🎯 Application URLs:"
echo "   Main App:       https://$APP_URL"
echo "   Voice Avatar:   https://$APP_URL/avatar  🎤"
echo "   Health Check:   https://$APP_URL/health"
echo ""
echo "📋 Quick Commands:"
echo ""
echo "   View logs:"
echo "   az containerapp logs show --name $CONTAINER_APP_NAME -g $RESOURCE_GROUP --follow"
echo ""
echo "   Test health:"
echo "   curl https://$APP_URL/health"
echo ""
echo "   Open avatar:"
echo "   open https://$APP_URL/avatar  # or visit in browser"
echo ""
echo "🎤 Voice Assistant is configured with:"
echo "   Model: $VOICELIVE_MODEL"
echo "   Voice: $VOICELIVE_VOICE"
echo ""
echo "🎉 Ready to use! Visit the avatar URL to start talking."
echo ""
