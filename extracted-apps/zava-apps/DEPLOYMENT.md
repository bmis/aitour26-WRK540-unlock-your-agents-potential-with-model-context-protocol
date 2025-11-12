# Zava Apps - Azure Deployment Guide

## One-Command Deployment 🚀

```bash
cd extracted-apps/zava-apps
azd up
```

**That's it!** This single command deploys everything automatically:
✅ Azure AI Services + AI Project  
✅ PostgreSQL with pgvector  
✅ Container Registry  
✅ Container Apps Environment  
✅ MCP Server + Agent Service  
✅ Docker images built and deployed  
✅ AI models deployment attempted  

## What Gets Deployed

| Resource | Purpose |
|----------|---------|
| Azure AI Services | All-in-one AI resource (OpenAI, embeddings, content safety) |
| AI Project | Child resource managing model deployments |
| PostgreSQL Flexible Server | Database with pgvector extension |
| Azure Container Registry | Stores Docker images |
| Container Apps Environment | Hosts microservices |
| MCP Server Container App | Model Context Protocol server (port 8001) |
| Agent Service Container App | Web UI with chat agent (port 8000) |
| Application Insights | Monitoring and telemetry |
| Log Analytics | Centralized logging |

## Manual Steps (Only If Needed)

### 1. Deploy AI Models (if auto-deployment fails)

Visit [Azure AI Foundry Portal](https://ai.azure.com):
1. Navigate to your AI Project (under AI Services account)
2. **Deployments** → **Create**
3. Deploy models with **exact names**:
   - `gpt-4o-mini` (model version: 2024-07-18)
   - `text-embedding-3-small` (model version: 1)

### 2. Initialize Database

```bash
pg_restore -h <server>.postgres.database.azure.com \
  -U <username> -d zava \
  scripts/backups/zava_retail_2025_07_21_postgres_rls.backup
```

## Accessing Your App

URLs displayed after deployment:
- **Agent UI**: `https://ca-agent-{hash}.{region}.azurecontainerapps.io`
- **MCP Server**: `https://ca-mcp-{hash}.{region}.azurecontainerapps.io/mcp`

## Common Commands

| Task | Command |
|------|---------|
| Redeploy infrastructure | `azd provision` |
| Redeploy apps only | `azd deploy` |
| Full redeployment | `azd up` |
| View logs | `azd monitor --logs` |
| Delete everything | `azd down` |

## Troubleshooting

### Container Apps logs:
```bash
az containerapp logs show --name <app-name> --resource-group <rg-name> --tail 50
```

### AI model check:
```bash
az ml online-deployment list --workspace-name <project-name> --resource-group <rg-name>
```

### Common Issues:
- **"Agent initialization failed"** → Deploy AI models in portal
- **Container Apps stuck** → Register provider: `az provider register -n Microsoft.App --wait`
- **PostgreSQL errors** → Check firewall rules and password format

## Configuration

All environment variables auto-configured:
- `PROJECT_ENDPOINT` - AI Foundry endpoint
- `POSTGRES_URL` - Auto-generated connection string
- `MCP_SERVER_URL` - Automatically linked
- Model names: `gpt-4o-mini`, `text-embedding-3-small`
