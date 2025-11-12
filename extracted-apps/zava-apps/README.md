# Zava Agent Applications

Complete AI-powered agent system for sales analysis with voice assistant capabilities, built with Azure AI Foundry and Model Context Protocol (MCP). Deployed in **Sweden Central** region.

## 📋 Overview

This repository contains two main applications with full Azure infrastructure automation:

1. **MCP Server** - Model Context Protocol server for database operations and sales analysis
2. **Agent Service** - AI agent with chat interface and voice assistant capabilities

## 🏗️ Architecture

```
┌─────────────────────┐
│   Agent Service     │
│  (FastAPI + Azure   │
│   AI Agents SDK)    │
└──────────┬──────────┘
           │
           │ MCP Protocol
           │
┌──────────▼──────────┐
│    MCP Server       │
│  (Sales Analysis)   │
└──────────┬──────────┘
           │
           │ SQL
           │
┌──────────▼──────────┐
│  PostgreSQL DB      │
│  (Zava Sales Data)  │
│  + pgvector + RLS   │
└─────────────────────┘
```

## 🚀 Features

### Agent Service
- **Chat Interface** - Web-based chat with AI agent
- **Voice Assistant** - Real-time voice interaction with Azure Voice Live
- **Avatar Support** - Visual avatar representation
- **Database Integration** - Natural language queries to PostgreSQL
- **Code Interpreter** - Generate charts and visualizations
- **Row Level Security** - Multi-tenant data isolation

### MCP Server
- **Database Tools** - Schema introspection and SQL execution
- **Semantic Search** - Product search with pgvector embeddings
- **Sales Analytics** - Query sales data with natural language
- **Chart Generation** - Create visualizations from data

## 🌍 Azure Region

Deployed in **Sweden Central** (`swedencentral`) region, optimized for:
- Azure AI Foundry services availability
- Low latency for European users
- GDPR compliance requirements

## 📦 Prerequisites

### Required
- **Azure Subscription** - Active Azure subscription with credits
- **Azure CLI** - Version 2.50.0 or higher
- **Azure Developer CLI (azd)** - Version 1.5.0 or higher
- **Python** - Version 3.11 or higher
- **Docker** - Version 20.10 or higher (for containerization)
- **Git** - For version control

### Azure Resources (Automatically Provisioned)
- ✅ **Azure AI Foundry Hub & Project** - Automated via Bicep
- ✅ **Azure OpenAI Models** - GPT-4o-mini and text-embedding-3-small
- ✅ **Azure PostgreSQL Flexible Server** - With pgvector extension
- ✅ **Application Insights** - For monitoring and telemetry
- ✅ **Azure Container Apps** - For hosting the applications
- ✅ **Azure Container Registry** - For storing Docker images
- ⚙️ **Azure Voice Live** (Optional) - For voice assistant features

All resources are provisioned automatically using `azd up` command!

## 🔧 Quick Start

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd zava-apps
```

### 2. Install Azure CLI Tools

```bash
# Install Azure CLI (if not installed)
curl -sL https://aka.ms/InstallAzureCLIDeb | sudo bash

# Install Azure Developer CLI
curl -fsSL https://aka.ms/install-azd.sh | bash

# Login to Azure
az login
azd auth login
```

### 3. Deploy Everything with One Command! 🎉

```bash
# Initialize azd environment (first time only)
azd init

# Deploy EVERYTHING: infrastructure + Docker images + applications
azd up
```

That's it! The `azd up` command will:
- ✅ Create all Azure resources (AI Foundry, PostgreSQL, Container Apps, ACR, etc.)
- ✅ Build Docker images for both applications
- ✅ Push images to Azure Container Registry
- ✅ Deploy Container Apps with the images
- ✅ Configure all networking and permissions

**Total deployment time**: ~5-8 minutes

### 4. Manual Steps After Deployment

#### Deploy AI Models (One-time setup)

After infrastructure is created, deploy models via Azure AI Foundry Portal:

1. Open Azure Portal → Navigate to your AI Foundry Project
2. Go to **"Deployments"** → **"Deploy model"**
3. Deploy these models:
   - **GPT Model**: `gpt-4o-mini` (deployment name: `gpt-4o-mini`)
   - **Embedding Model**: `text-embedding-3-small` (deployment name: `text-embedding-3-small`)

> **Note**: Model deployment names MUST match those in the infrastructure (already configured in Bicep)

### 5. Initialize Database (Optional)

If you have a database backup to restore:

```bash
# Get connection string from azd outputs
azd env get-values | grep POSTGRES

# Restore backup (if available)
cd scripts/backups
./restore-backup.sh <backup-file.backup>
```
  --sku-name Standard_B2s \
  --tier Burstable \
  --version 16 \
  --storage-size 32

# Create database
az postgres flexible-server db create \
  --resource-group $RESOURCE_GROUP \
  --server-name $DB_SERVER_NAME \
  --database-name $DB_NAME

# Configure firewall (allow Azure services)
az postgres flexible-server firewall-rule create \
  --resource-group $RESOURCE_GROUP \
  --name $DB_SERVER_NAME \
  --rule-name AllowAzureServices \
  --start-ip-address 0.0.0.0 \
  --end-ip-address 0.0.0.0
```

#### d. Initialize Database Schema

You need to populate the database with Zava sales data. Use the scripts from the original repository:

```bash
# Clone the original repository for database setup
git clone https://github.com/microsoft/aitour26-WRK540-unlock-your-agents-potential-with-model-context-protocol
cd aitour26-WRK540-unlock-your-agents-potential-with-model-context-protocol/data/database

# Set environment variables
export POSTGRES_URL="postgresql://$DB_ADMIN_USER:$DB_ADMIN_PASSWORD@$DB_SERVER_NAME.postgres.database.azure.com:5432/$DB_NAME"

# Run database generation script
python generate_zava_postgres.py
```

#### e. Application Insights

```bash
# Create Application Insights
APPINSIGHTS_NAME="appi-zava-agent"

az monitor app-insights component create \
  --app $APPINSIGHTS_NAME \
  --location $LOCATION \
  --resource-group $RESOURCE_GROUP
```

### 4. Configure Environment Variables

Copy the template and fill in your values:

```bash
cp .env.template .env
```

Edit `.env` with your configuration:

```bash
# Azure AI Foundry
PROJECT_ENDPOINT=https://your-project.cognitiveservices.azure.com
GPT_MODEL_DEPLOYMENT_NAME=gpt-4o-mini
EMBEDDING_MODEL_DEPLOYMENT_NAME=text-embedding-3-small

# Database
POSTGRES_URL=postgresql://zavaadmin:YourPassword@psql-zava-agent.postgres.database.azure.com:5432/zava_db

# Application Insights
APPLICATIONINSIGHTS_CONNECTION_STRING=InstrumentationKey=xxx;IngestionEndpoint=https://xxx.in.applicationinsights.azure.com/;LiveEndpoint=https://xxx.livediagnostics.monitor.azure.com/

# Optional: Voice Assistant
AZURE_VOICELIVE_ENDPOINT=https://your-service.cognitiveservices.azure.com/openai/realtime?api-version=2024-10-01-preview
AZURE_VOICELIVE_API_KEY=your-api-key
VOICELIVE_MODEL=gpt-realtime
VOICELIVE_VOICE=en-US-AvaNeural
```

### 5. Local Development

#### Run MCP Server

```bash
cd mcp-server
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

cd mcp_server/sales_analysis
python sales_analysis.py
```

MCP Server will be available at `http://localhost:8001`

#### Run Agent Service

```bash
cd agent-service
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Set MCP_SERVER_URL to point to local MCP server
export MCP_SERVER_URL=http://localhost:8001/mcp

cd workshop
python app.py
```

Agent Service will be available at `http://localhost:8006`

### 6. Deploy to Azure

#### Option A: Azure Developer CLI (Recommended)

```bash
# Initialize azd environment
azd init

# Provision infrastructure and deploy
azd up

# Or deploy only (after initial provision)
azd deploy
```

#### Option B: Docker + Azure Container Apps

```bash
# Build Docker images
docker build -f Dockerfile.mcp -t zava-mcp-server:latest .
docker build -f Dockerfile.agent -t zava-agent-service:latest .

# Tag for Azure Container Registry
ACR_NAME="<your-acr-name>"
docker tag zava-mcp-server:latest $ACR_NAME.azurecr.io/zava-mcp-server:latest
docker tag zava-agent-service:latest $ACR_NAME.azurecr.io/zava-agent-service:latest

# Push to ACR
az acr login --name $ACR_NAME
docker push $ACR_NAME.azurecr.io/zava-mcp-server:latest
docker push $ACR_NAME.azurecr.io/zava-agent-service:latest

# Deploy to Container Apps (requires Container Apps environment setup)
# See Azure documentation for Container Apps deployment
```

## 📝 Environment Variables Reference

### Required Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `PROJECT_ENDPOINT` | Azure AI Foundry project endpoint | `https://your-project.cognitiveservices.azure.com` |
| `GPT_MODEL_DEPLOYMENT_NAME` | GPT model deployment name | `gpt-4o-mini` |
| `EMBEDDING_MODEL_DEPLOYMENT_NAME` | Embedding model deployment name | `text-embedding-3-small` |
| `POSTGRES_URL` | PostgreSQL connection string | `postgresql://user:pass@host:5432/db` |
| `APPLICATIONINSIGHTS_CONNECTION_STRING` | Application Insights connection | `InstrumentationKey=xxx;...` |

### Optional Variables

| Variable | Description | Default | Example |
|----------|-------------|---------|---------|
| `MCP_SERVER_URL` | MCP server URL (production) | - | `https://your-mcp.azurewebsites.net/mcp` |
| `MCP_SERVER_PORT` | MCP server port (local dev) | `8001` | `8001` |
| `AZURE_VOICELIVE_ENDPOINT` | Voice assistant endpoint | - | `https://your-service.cognitiveservices.azure.com/openai/realtime?api-version=2024-10-01-preview` |
| `AZURE_VOICELIVE_API_KEY` | Voice assistant API key | - | `your-api-key` |
| `VOICELIVE_MODEL` | Voice assistant model | `gpt-realtime` | `gpt-4o-realtime-preview` |
| `VOICELIVE_VOICE` | Text-to-Speech voice | `en-US-AvaNeural` | `pl-PL-MarekNeural` |
| `DISABLE_DEV_TUNNEL` | Disable dev tunnel in prod | `false` | `true` |
| `PORT` | Application port | `8006` (agent), `8001` (mcp) | `8006` |

## 🔒 Security Notes

- **Never commit `.env` files** - they contain sensitive credentials
- Use **Azure Key Vault** for production secrets
- Enable **Azure Managed Identity** for authentication
- Configure **Row Level Security (RLS)** in PostgreSQL
- Use **HTTPS only** in production
- Rotate API keys regularly

## 📚 API Documentation

### Agent Service Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Main chat interface |
| `/avatar` | GET | Voice assistant interface |
| `/health` | GET | Health check |
| `/chat/stream` | GET/POST | Stream chat responses |
| `/chat/clear` | DELETE | Clear chat session |
| `/ws/voice` | WebSocket | Voice assistant connection |
| `/agent/rls-users` | GET | List available RLS users |

### MCP Server Tools

| Tool | Description |
|------|-------------|
| `get_multiple_table_schemas` | Get database schema information |
| `execute_sales_query` | Execute SQL query on sales database |
| `get_current_utc_date` | Get current UTC date/time |
| `semantic_search_products` | Search products using embeddings |

## 🛠️ Development

### Project Structure

```
zava-apps/
├── agent-service/          # AI Agent application
│   ├── workshop/           # Main application code
│   │   ├── app.py         # FastAPI application
│   │   ├── config.py      # Configuration
│   │   ├── chat_manager.py # Chat management
│   │   ├── voice_assistant.py # Voice assistant
│   │   └── static/        # Web interface
│   ├── shared/            # Shared resources
│   └── requirements.txt   # Python dependencies
│
├── mcp-server/            # MCP Server
│   ├── mcp_server/
│   │   └── sales_analysis/ # Sales analysis tools
│   │       ├── sales_analysis.py # Main MCP server
│   │       ├── config.py         # Configuration
│   │       └── *.py              # Tool implementations
│   └── requirements.txt   # Python dependencies
│
├── infra/                 # Infrastructure as Code (Bicep)
├── .env.template          # Environment variables template
├── .gitignore             # Git ignore rules
├── azure.yaml             # Azure Developer CLI config
├── Dockerfile.mcp         # MCP Server Docker image
├── Dockerfile.agent       # Agent Service Docker image
└── README.md              # This file
```

### Adding New Features

1. **New MCP Tool**: Add to `mcp-server/mcp_server/sales_analysis/`
2. **New Agent Instructions**: Update `agent-service/shared/instructions/`
3. **UI Changes**: Modify `agent-service/workshop/static/`

### Testing

```bash
# Run tests for MCP Server
cd mcp-server
pytest

# Run tests for Agent Service
cd agent-service
pytest
```

## 🐛 Troubleshooting

### Common Issues

**"Agent not initialized"**
- Check `PROJECT_ENDPOINT` is correct
- Verify Azure AI Foundry project exists
- Ensure models are deployed

**"Database connection failed"**
- Check `POSTGRES_URL` format
- Verify PostgreSQL server firewall rules
- Test connection with `psql` or database client

**"MCP tools not available"**
- Set `MCP_SERVER_URL` in production
- For local dev, ensure MCP server is running
- Check `dev_tunnel.log` for tunnel URL

**"Voice assistant not working"**
- Verify `AZURE_VOICELIVE_ENDPOINT` and `AZURE_VOICELIVE_API_KEY`
- Check if GPT Realtime model is deployed
- Ensure WebSocket connection is allowed

## 📄 License

This project is based on Microsoft AI Tour WRK540 workshop materials.

Original repository: https://github.com/microsoft/aitour26-WRK540-unlock-your-agents-potential-with-model-context-protocol

## 🤝 Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📞 Support

For issues and questions:
- Check [troubleshooting section](#-troubleshooting)
- Review [Azure AI documentation](https://learn.microsoft.com/azure/ai-services/)
- Open an issue in this repository

## 🎯 Roadmap

- [ ] Add Bicep infrastructure templates
- [ ] CI/CD pipeline with GitHub Actions
- [ ] Kubernetes deployment option
- [ ] Multi-language support
- [ ] Enhanced monitoring dashboards
- [ ] Automated testing suite

---

**Built with ❤️ using Azure AI Foundry and Model Context Protocol**
