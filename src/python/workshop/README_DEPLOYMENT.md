# Azure AI Agent Service - Workshop Application

**To jest główna aplikacja** - pełny agent AI z logiką, MCP serverem i REST API.

## 🎯 Co to jest?

Ta aplikacja (`src/python/workshop/app.py`) to kompletny AI Agent Service który zawiera:
- ✅ Logikę agenta AI (Azure AI Agents)
- ✅ MCP Server dla PostgreSQL
- ✅ REST API endpoints
- ✅ Zarządzanie sesjami czatu
- ✅ Semantic search
- ✅ Code interpreter
- ✅ Row-Level Security (RLS)

## 📦 Różnica vs Web Frontend

| Komponent | Lokalizacja | Opis |
|-----------|-------------|------|
| **Agent Service** | `src/python/workshop/` | ⭐ **TEN** - Główna aplikacja z logiką AI |
| Web Frontend | `src/shared/webapp/` | Tylko UI (wymaga Agent Service) |

## 🚀 Szybki Start - Wdrożenie do Azure

### WAŻNE: Ta aplikacja zawiera WSZYSTKO czego potrzebujesz!

```bash
cd /workspace/src/python/workshop

# 1. Znajdź PostgreSQL connection string
./find_postgres.sh

# 2. Edytuj deploy_to_azure.sh i ustaw:
#    - POSTGRES_URL
#    - PROJECT_ENDPOINT
#    - inne zmienne

# 3. Wdróż
./deploy_to_azure.sh
```

## ⚙️ Wymagane Zmienne Środowiskowe

```bash
# Azure AI Project
PROJECT_ENDPOINT="https://..."
GPT_MODEL_DEPLOYMENT_NAME="gpt-4o-mini"
EMBEDDING_MODEL_DEPLOYMENT_NAME="text-embedding-3-small"

# PostgreSQL - WYMAGANE dla MCP Server
POSTGRES_URL="postgresql://user:pass@server.postgres.database.azure.com:5432/zava"

# Application Insights
APPLICATIONINSIGHTS_CONNECTION_STRING="..."

# App Configuration
PORT=8000
WEBSITES_PORT=8000
```

## 📝 Endpoints

Po wdrożeniu aplikacja udostępnia:

```
GET  /              - Health check / status
GET  /health        - Health endpoint dla App Service
POST /chat/stream   - Streaming chat endpoint
DELETE /chat/clear  - Wyczyść sesję czatu
POST /upload        - Upload plików
GET  /files/{name}  - Pobierz wygenerowane pliki
GET  /agent/rls-users - Lista użytkowników RLS
```

## 🏗️ Architektura

```
Azure App Service (Docker Container)
    │
    ├─ Azure AI Agent
    │   ├─ GPT-4o-mini
    │   ├─ Text Embeddings
    │   └─ Semantic Search
    │
    ├─ MCP Server
    │   └─ PostgreSQL Tools
    │       ├─ Query execution
    │       ├─ Schema inspection
    │       └─ Row-Level Security
    │
    └─ REST API
        └─ FastAPI
```

## 📚 Dodatkowe Zasoby

- [QUICKSTART.md](QUICKSTART.md) - Szybkie wdrożenie krok po kroku
- [DEPLOYMENT.md](DEPLOYMENT.md) - Szczegółowa dokumentacja
- [PRE_DEPLOYMENT_CHECKLIST.md](PRE_DEPLOYMENT_CHECKLIST.md) - Lista kontrolna przed wdrożeniem
- [AZURE_CLI_CHEATSHEET.md](AZURE_CLI_CHEATSHEET.md) - Przydatne komendy

## 🐛 Rozwiązywanie Problemów

### Problem: "Error checking health of agent service"
**Przyczyna**: Wdrożono tylko Web Frontend (`src/shared/webapp`) zamiast Agent Service (`src/python/workshop`)

**Rozwiązanie**: Wdróż tę aplikację (workshop), nie webapp!

```bash
cd /workspace/src/python/workshop
./deploy_to_azure.sh
```

### Problem: PostgreSQL connection error
```bash
# Sprawdź firewall
./find_postgres.sh

# Dodaj regułę dla Azure Services
az postgres flexible-server firewall-rule create \
  --name AllowAzureServices \
  --resource-group rg-zava-agent-wks-28102025 \
  --server-name <server-name> \
  --start-ip-address 0.0.0.0 \
  --end-ip-address 0.0.0.0
```

### Problem: Slow startup
Agent wymaga inicjalizacji MCP server i Azure AI, co może zająć 30-60 sekund.

## 🔄 Aktualizacja

```bash
# Szybka aktualizacja
./quick_deploy.sh

# Lub pełne wdrożenie
./deploy_to_azure.sh
```

## 📊 Monitorowanie

```bash
# Logi na żywo
az webapp log tail \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025

# Application Insights w Azure Portal
```

---

**Wersja**: 1.0.0  
**Ostatnia aktualizacja**: Październik 2025
