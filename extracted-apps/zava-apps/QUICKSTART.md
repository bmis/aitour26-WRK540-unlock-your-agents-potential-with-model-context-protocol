# 🚀 Quick Start Guide - Zava Agent Apps

Get up and running in 15 minutes with this quick start guide.

## Prerequisites (5 minutes)

```bash
# Install Azure CLI
curl -sL https://aka.ms/InstallAzureCLIDeb | sudo bash

# Install Azure Developer CLI
curl -fsSL https://aka.ms/install-azd.sh | bash

# Login
az login
azd auth login
```

## Clone and Configure (2 minutes)

```bash
# Clone repository
git clone <your-repo-url>
cd zava-apps

# Copy environment template
cp .env.template .env
```

## Azure Resources (5 minutes)

### Create AI Foundry Project
1. Visit https://ai.azure.com
2. Create Hub: `hub-zava-agent`
3. Create Project: `proj-zava-agent`
4. Deploy Models:
   - `gpt-4o-mini` (deployment name: `gpt-4o-mini`)
   - `text-embedding-3-small` (deployment name: `text-embedding-3-small`)

### Configure Environment
Edit `.env` file with your values:

```bash
# Required
PROJECT_ENDPOINT=https://your-project.cognitiveservices.azure.com
GPT_MODEL_DEPLOYMENT_NAME=gpt-4o-mini
EMBEDDING_MODEL_DEPLOYMENT_NAME=text-embedding-3-small
POSTGRES_URL=postgresql://user:pass@host:5432/zava_db
APPLICATIONINSIGHTS_CONNECTION_STRING=InstrumentationKey=xxx;...

# Optional (Voice Assistant)
AZURE_VOICELIVE_ENDPOINT=https://your-service.cognitiveservices.azure.com/openai/realtime?api-version=2024-10-01-preview
AZURE_VOICELIVE_API_KEY=your-key
```

## Deploy (3 minutes)

```bash
# Deploy everything to Azure
azd up

# When prompted:
# - Environment: "dev"
# - Location: "eastus2"
# - Subscription: Select your subscription
```

Wait for deployment (~5-10 minutes).

## Test

```bash
# Get URLs
azd env get-values | grep URL

# Open in browser
open $(azd env get-value AGENT_SERVICE_URL)
```

## Local Development (Alternative)

### Run MCP Server
```bash
cd mcp-server
pip install -r requirements.txt
cd mcp_server/sales_analysis
python sales_analysis.py
```

### Run Agent Service
```bash
cd agent-service
pip install -r requirements.txt
export MCP_SERVER_URL=http://localhost:8001/mcp
cd workshop
python app.py
```

Open http://localhost:8006

## Need Help?

- **Full Documentation**: See `README.md`
- **Deployment Guide**: See `DEPLOYMENT.md`
- **Architecture**: See `SUMMARY.md`

## Common Issues

**"Agent not initialized"**
```bash
# Check PROJECT_ENDPOINT in .env
# Verify models are deployed in Azure AI Foundry
```

**"Database connection failed"**
```bash
# Create PostgreSQL server:
az postgres flexible-server create \
  --resource-group rg-zava-agent \
  --name psql-zava-$(openssl rand -hex 4) \
  --location eastus2 \
  --admin-user zavaadmin \
  --admin-password "YourSecurePassword123!" \
  --sku-name Standard_B2s \
  --version 16 \
  --public-access 0.0.0.0

# Initialize database with Zava data
# See DEPLOYMENT.md Step 5
```

**"Voice assistant not working"**
- Voice assistant is optional
- Skip if you don't need voice features
- Or deploy GPT Realtime API (see DEPLOYMENT.md Step 7)

---

**That's it! You're ready to go! 🎉**

For detailed setup and troubleshooting, see the full documentation.
