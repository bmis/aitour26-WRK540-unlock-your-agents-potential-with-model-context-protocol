# Deployment Notes - Zava Agent

## Architecture Changes

### AI Foundry Approach
- **AI Foundry Project** automatically provisions AI Services connection
- No separate Cognitive Services account needed
- Models (GPT-4o-mini, text-embedding-3-small) deployed **manually via Portal** after infrastructure creation

### Simplified Infrastructure
Bicep creates:
- Azure AI Foundry Hub + Project
- PostgreSQL Flexible Server (with auto-generated password)
- Container Registry (ACR)
- Container Apps Environment + Application Insights
- 2 Container Apps: MCP Server + Agent Service

NOT created by Bicep (manual steps):
- AI Model deployments (GPT-4o-mini, text-embedding-3-small)
- RBAC for Cognitive Services (handled by AI Foundry Project)

## Deployment Steps

### 1. Infrastructure Deployment
```bash
cd /workspace/extracted-apps/zava-apps
azd provision --environment zava-test
```

### 2. Deploy AI Models (Manual)
1. Go to Azure Portal → AI Foundry Project
2. Deploy models:
   - **gpt-4o-mini** (name: `gpt-4o-mini`)
   - **text-embedding-3-small** (name: `text-embedding-3-small`)
3. Note: Model deployment names MUST match those in Container Apps env vars

### 3. Build and Push Container Images
```bash
# Build MCP Server
cd src/python/mcp-server
docker build -t <ACR_NAME>.azurecr.io/mcp-server:latest .
docker push <ACR_NAME>.azurecr.io/mcp-server:latest

# Build Agent Service
cd ../agent-service
docker build -t <ACR_NAME>.azurecr.io/agent-service:latest .
docker push <ACR_NAME>.azurecr.io/agent-service:latest
```

### 4. Initialize Database
```bash
# Run db-init job with backup restore
az containerapp job create \
  --name db-init-job \
  --resource-group rg-zava-agent \
  --environment <CONTAINER_APPS_ENV_ID> \
  --image <ACR_NAME>.azurecr.io/db-init:latest \
  --env-vars POSTGRES_CONNECTION_STRING=<CONNECTION_STRING>
```

## Key Configuration

### Environment Variables (Container Apps)
- `PROJECT_ENDPOINT`: From AI Foundry Project output
- `GPT_MODEL_DEPLOYMENT_NAME`: `gpt-4o-mini`
- `EMBEDDING_MODEL_DEPLOYMENT_NAME`: `text-embedding-3-small`
- `MCP_SERVER_URL`: Auto-configured from MCP Server output
- `POSTGRES_CONNECTION_STRING`: Auto-configured from PostgreSQL output

### Authentication
- Container Apps use **System-assigned Managed Identity**
- AI Foundry Project handles AI Services authentication
- PostgreSQL uses auto-generated password (no user input)

## Troubleshooting

### Models Not Accessible
- Ensure models are deployed in AI Foundry Project
- Verify model deployment names match env vars
- Check Managed Identity has Cognitive Services OpenAI User role

### Database Connection Issues
- Verify PostgreSQL firewall allows Container Apps subnet
- Check connection string format in env vars
- Ensure pgvector extension is enabled

## Security Notes
- PostgreSQL password auto-generated: `uniqueString + 'Aa1!'`
- No secrets in code or environment files
- All sensitive values in Azure Key Vault (via AI Foundry)
- Managed Identity for authentication where possible
