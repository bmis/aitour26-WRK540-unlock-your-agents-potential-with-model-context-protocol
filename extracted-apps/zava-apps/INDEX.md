# 📚 Documentation Index - Zava Agent Applications

## Getting Started

### 🎯 New Users - Start Here
1. **[QUICKSTART.md](QUICKSTART.md)** - Get running in 15 minutes
   - Prerequisites installation
   - Quick deployment steps
   - Common issues and fixes

2. **[README.md](README.md)** - Complete overview
   - Features and architecture
   - Development setup
   - API documentation

### 📖 Detailed Guides

3. **[DEPLOYMENT.md](DEPLOYMENT.md)** - Step-by-step deployment
   - Azure resources creation
   - Database initialization
   - Production deployment
   - Monitoring and troubleshooting

4. **[SUMMARY.md](SUMMARY.md)** - Technical summary
   - Repository structure
   - Architecture diagram
   - Environment variables reference
   - Security features

## Configuration Files

### Application Configuration
- **[.env.template](.env.template)** - Environment variables template
  - Copy to `.env` and fill in your values
  - Never commit `.env` to git!

- **[azure.yaml](azure.yaml)** - Azure Developer CLI configuration
  - Service definitions
  - Deployment hooks

### Docker Configuration
- **[Dockerfile.mcp](Dockerfile.mcp)** - MCP Server container
- **[Dockerfile.agent](Dockerfile.agent)** - Agent Service container

### Infrastructure as Code
- **[infra/main.bicep](infra/main.bicep)** - Main Bicep template
- **[infra/modules/](infra/modules/)** - Bicep modules
  - Container Registry
  - Container Apps Environment
  - MCP Server deployment
  - Agent Service deployment

## Source Code

### Agent Service
- **[agent-service/workshop/app.py](agent-service/workshop/app.py)** - Main application
- **[agent-service/workshop/config.py](agent-service/workshop/config.py)** - Configuration
- **[agent-service/workshop/voice_assistant.py](agent-service/workshop/voice_assistant.py)** - Voice features
- **[agent-service/workshop/static/](agent-service/workshop/static/)** - Web UI

### MCP Server
- **[mcp-server/mcp_server/sales_analysis/](mcp-server/mcp_server/sales_analysis/)** - MCP tools
  - Database operations
  - Semantic search
  - Chart generation

## Quick Reference

### Environment Variables
See `.env.template` for complete list. Required variables:
- `PROJECT_ENDPOINT` - Azure AI Foundry endpoint
- `GPT_MODEL_DEPLOYMENT_NAME` - GPT model name
- `EMBEDDING_MODEL_DEPLOYMENT_NAME` - Embedding model name
- `POSTGRES_URL` - Database connection string
- `APPLICATIONINSIGHTS_CONNECTION_STRING` - Monitoring

### Deployment Commands

**Deploy to Azure:**
```bash
azd up
```

**Local Development:**
```bash
# MCP Server
cd mcp-server && python mcp_server/sales_analysis/sales_analysis.py

# Agent Service
cd agent-service/workshop && python app.py
```

### Endpoints

**Agent Service:**
- Chat: `http://localhost:8006/`
- Voice Assistant: `http://localhost:8006/avatar`
- Health Check: `http://localhost:8006/health`
- API: `http://localhost:8006/chat/stream`

**MCP Server:**
- MCP Endpoint: `http://localhost:8001/mcp`

## Need Help?

### By Use Case

**First Time Setup:**
→ Start with [QUICKSTART.md](QUICKSTART.md)

**Understanding the System:**
→ Read [README.md](README.md) and [SUMMARY.md](SUMMARY.md)

**Production Deployment:**
→ Follow [DEPLOYMENT.md](DEPLOYMENT.md) step-by-step

**Troubleshooting:**
→ Check DEPLOYMENT.md "Troubleshooting" section

**Contributing:**
→ See README.md "Contributing" section

### Common Tasks

**Update application:**
```bash
azd deploy
```

**View logs:**
```bash
az containerapp logs show --name <app-name> --follow
```

**Scale application:**
→ Edit `infra/modules/*-app.bicep` and redeploy

**Change models:**
→ Update model deployments in Azure AI Foundry
→ Update `.env` file with new deployment names

## Resources

### External Documentation
- [Azure AI Foundry](https://ai.azure.com)
- [Model Context Protocol](https://modelcontextprotocol.io)
- [Azure Developer CLI](https://learn.microsoft.com/azure/developer/azure-developer-cli/)
- [Azure Container Apps](https://learn.microsoft.com/azure/container-apps/)

### Original Project
- [Microsoft AI Tour WRK540](https://github.com/microsoft/aitour26-WRK540-unlock-your-agents-potential-with-model-context-protocol)

## Document Versions

| File | Purpose | Last Updated |
|------|---------|--------------|
| INDEX.md | This file - Navigation | 2025-11-03 |
| QUICKSTART.md | Quick start guide | 2025-11-03 |
| README.md | Complete overview | 2025-11-03 |
| DEPLOYMENT.md | Deployment guide | 2025-11-03 |
| SUMMARY.md | Technical summary | 2025-11-03 |

---

**📍 You are here: Documentation Index**

Choose your path:
- 🚀 **New user?** → [QUICKSTART.md](QUICKSTART.md)
- 📖 **Want details?** → [README.md](README.md)
- 🏗️ **Ready to deploy?** → [DEPLOYMENT.md](DEPLOYMENT.md)
