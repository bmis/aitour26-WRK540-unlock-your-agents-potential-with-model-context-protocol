# Zava Agent Applications - Extraction Summary

## 📦 What Was Extracted

Successfully extracted and restored code from Docker images:
- **tauron-mcp-server:latest** → MCP Server application
- **tauron-agent-service:20251030** → Agent Service application

All references to "Tauron" have been replaced with "Zava" to restore the original application context.

## 📁 Repository Structure

```
zava-apps/
├── agent-service/              # AI Agent with chat and voice assistant
│   ├── workshop/              # Main application code
│   │   ├── app.py            # FastAPI application entry point
│   │   ├── config.py         # Configuration management
│   │   ├── chat_manager.py   # Chat session management
│   │   ├── voice_assistant.py # Voice assistant with Azure Voice Live
│   │   ├── stream_event_handler.py # Event streaming
│   │   ├── utilities.py      # Helper utilities
│   │   └── static/           # Web interface (HTML/CSS/JS)
│   │       ├── index.html    # Chat interface
│   │       ├── avatar.html   # Voice assistant UI
│   │       ├── avatar_chat.html # Combined interface
│   │       └── styles.css    # Styling
│   ├── shared/               # Shared resources
│   │   └── instructions/     # Agent instructions
│   ├── mcp_server/           # MCP server copy (for reference)
│   └── requirements.txt      # Python dependencies
│
├── mcp-server/               # Model Context Protocol Server
│   ├── mcp_server/
│   │   └── sales_analysis/  # Sales analysis tools
│   │       ├── sales_analysis.py # Main MCP server
│   │       ├── sales_analysis_postgres.py # PostgreSQL tools
│   │       ├── sales_analysis_text_embeddings.py # Semantic search
│   │       ├── chart_generator.py # Chart generation
│   │       └── config.py     # Configuration
│   └── requirements.txt      # Python dependencies
│
├── infra/                    # Infrastructure as Code
│   ├── main.bicep           # Main Bicep template
│   ├── main.parameters.example.json # Parameters example
│   └── modules/             # Bicep modules
│       ├── container-registry.bicep # Azure Container Registry
│       ├── container-apps-env.bicep # Container Apps Environment
│       ├── mcp-server-app.bicep     # MCP Server deployment
│       └── agent-service-app.bicep  # Agent Service deployment
│
├── .github/                 # GitHub configurations
│   └── workflows/           # (Ready for CI/CD pipelines)
│
├── Dockerfile.mcp           # MCP Server Docker image
├── Dockerfile.agent         # Agent Service Docker image
├── azure.yaml               # Azure Developer CLI configuration
├── .env.template            # Environment variables template
├── .gitignore               # Git ignore rules (protects secrets)
├── README.md                # Main documentation
├── DEPLOYMENT.md            # Detailed deployment guide
└── SUMMARY.md               # This file
```

## 🔑 Required Environment Variables

### Core Variables (Required)
1. **PROJECT_ENDPOINT** - Azure AI Foundry project endpoint
2. **GPT_MODEL_DEPLOYMENT_NAME** - GPT model deployment name
3. **EMBEDDING_MODEL_DEPLOYMENT_NAME** - Embedding model deployment name
4. **POSTGRES_URL** - PostgreSQL database connection string
5. **APPLICATIONINSIGHTS_CONNECTION_STRING** - Application Insights for monitoring

### Optional Variables (Voice Assistant)
6. **AZURE_VOICELIVE_ENDPOINT** - Azure Voice Live / GPT Realtime API endpoint
7. **AZURE_VOICELIVE_API_KEY** - Voice Live API key
8. **VOICELIVE_MODEL** - Voice model name (default: gpt-realtime)
9. **VOICELIVE_VOICE** - TTS voice name (default: en-US-AvaNeural)

### Deployment Variables
10. **MCP_SERVER_URL** - MCP server URL (for production deployments)
11. **MCP_SERVER_PORT** - Local MCP server port (default: 8001)
12. **DISABLE_DEV_TUNNEL** - Disable dev tunnel in production (true/false)

## 🎯 Key Features

### Agent Service
- ✅ Web-based chat interface
- ✅ Voice assistant with real-time audio
- ✅ Avatar visual representation
- ✅ Database integration via MCP
- ✅ Code interpreter for visualizations
- ✅ Row Level Security support
- ✅ Multi-session management

### MCP Server
- ✅ PostgreSQL database tools
- ✅ Schema introspection
- ✅ SQL query execution
- ✅ Semantic product search
- ✅ Chart generation
- ✅ Current date/time utilities

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        Users                                │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      │ HTTPS
                      │
┌─────────────────────▼───────────────────────────────────────┐
│              Agent Service (Port 8006)                      │
│  - FastAPI Application                                      │
│  - Chat Interface                                           │
│  - Voice Assistant (Azure Voice Live)                       │
│  - Azure AI Agents SDK                                      │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      │ MCP Protocol (HTTP/SSE)
                      │
┌─────────────────────▼───────────────────────────────────────┐
│              MCP Server (Port 8001)                         │
│  - Model Context Protocol Implementation                    │
│  - Database Tools                                           │
│  - Semantic Search                                          │
│  - Chart Generation                                         │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      │ SQL (PostgreSQL Protocol)
                      │
┌─────────────────────▼───────────────────────────────────────┐
│          PostgreSQL Database (Port 5432)                    │
│  - Zava Sales Data                                          │
│  - Products, Stores, Orders                                 │
│  - Row Level Security (RLS)                                 │
└─────────────────────────────────────────────────────────────┘
```

## 🚀 Deployment Options

### Option 1: Azure Developer CLI (Recommended)
```bash
# One-command deployment
azd up
```

### Option 2: Docker + Manual Deployment
```bash
# Build images
docker build -f Dockerfile.mcp -t zava-mcp-server:latest .
docker build -f Dockerfile.agent -t zava-agent-service:latest .

# Deploy to Azure Container Apps
# (requires ACR and Container Apps environment setup)
```

### Option 3: Local Development
```bash
# Run MCP Server
cd mcp-server && python mcp_server/sales_analysis/sales_analysis.py

# Run Agent Service
cd agent-service/workshop && python app.py
```

## 📋 Prerequisites

### Must Have
- Azure Subscription with Owner/Contributor role
- Azure CLI (v2.50.0+)
- Azure Developer CLI (v1.5.0+)
- Docker (v20.10+)
- Python 3.11+
- Git

### Azure Resources Needed
- Azure AI Foundry Hub & Project
- GPT model deployment (gpt-4o-mini or gpt-4o)
- Embedding model deployment (text-embedding-3-small)
- Azure PostgreSQL Flexible Server
- Application Insights
- Azure Container Apps (for cloud deployment)
- Azure Container Registry (for cloud deployment)
- Azure Voice Live (optional, for voice assistant)

## 🔒 Security Features

### Implemented
- ✅ `.gitignore` protects sensitive files (.env, keys, credentials)
- ✅ Environment variables for all secrets
- ✅ `.env.template` for safe configuration sharing
- ✅ Row Level Security in PostgreSQL
- ✅ HTTPS only in production (Container Apps)
- ✅ Health check endpoints
- ✅ Container security (non-root user recommended)

### Recommended for Production
- [ ] Use Azure Key Vault for secrets
- [ ] Enable Managed Identity for authentication
- [ ] Implement API rate limiting
- [ ] Enable Web Application Firewall
- [ ] Set up automated backups
- [ ] Configure monitoring alerts
- [ ] Implement log retention policies

## 📝 Important Notes

### ⚠️ Security Warnings
1. **NEVER commit `.env` files to git** - they contain sensitive credentials
2. **Rotate API keys regularly** - especially after development
3. **Use Managed Identity in production** - instead of API keys
4. **Review firewall rules** - ensure PostgreSQL is properly secured
5. **Enable SSL/TLS** - for all connections in production

### 💡 Best Practices
1. **Use `.env.template`** - as a guide for required variables
2. **Test locally first** - before deploying to Azure
3. **Monitor logs** - in Application Insights
4. **Set up alerts** - for errors and performance issues
5. **Document changes** - when modifying code or infrastructure

## 🔄 Next Steps

1. **Review Documentation**
   - Read `README.md` for overview
   - Read `DEPLOYMENT.md` for step-by-step deployment

2. **Set Up Azure Resources**
   - Create AI Foundry project
   - Deploy AI models
   - Create PostgreSQL database
   - Initialize database schema

3. **Configure Environment**
   - Copy `.env.template` to `.env`
   - Fill in all required values
   - Test configuration locally

4. **Deploy Application**
   - Use `azd up` for cloud deployment
   - Or run locally for development

5. **Test Functionality**
   - Access web interface
   - Test chat with database queries
   - Try voice assistant (if configured)

## 📚 Additional Resources

- **Original Repository**: https://github.com/microsoft/aitour26-WRK540-unlock-your-agents-potential-with-model-context-protocol
- **Azure AI Foundry**: https://ai.azure.com
- **Model Context Protocol**: https://modelcontextprotocol.io
- **Azure Developer CLI**: https://learn.microsoft.com/azure/developer/azure-developer-cli/

## 🤝 Contributing

This repository is ready for collaborative development:
- Fork and create pull requests
- Follow existing code structure
- Update documentation for changes
- Test thoroughly before submitting

## 📄 License

Based on Microsoft AI Tour WRK540 workshop materials.

---

**Repository extracted and prepared on:** November 3, 2025

**Status:** ✅ Ready for deployment

**All Tauron references replaced with Zava:** ✅ Complete

**Security reviewed:** ✅ No credentials in repository
