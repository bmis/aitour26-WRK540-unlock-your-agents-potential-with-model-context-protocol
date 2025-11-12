# Zava Agent Environment Configuration

**Generated:** 2025-11-07  
**Environment:** Production (Azure Sweden Central)  
**Application:** Asystent Sprzedaży z Emilką (Voice Assistant + Chat Agent)

---

## 📋 Table of Contents

1. [Overview](#overview)
2. [Azure Resources](#azure-resources)
3. [Container Apps](#container-apps)
4. [Database](#database)
5. [AI Services](#ai-services)
6. [Networking](#networking)
7. [Security & Authentication](#security--authentication)
8. [Environment Variables](#environment-variables)
9. [Deployment Information](#deployment-information)
10. [Application Architecture](#application-architecture)

---

## Overview

**Resource Group:** `rg-zava-test`  
**Subscription ID:** `dea18f74-90bb-4159-a155-85edf2532e08`  
**Region:** Sweden Central  
**Environment Type:** Production  

### Applications Deployed

1. **Agent Service** - FastAPI web app with voice assistant and chat
2. **MCP Server** - Model Context Protocol server for PostgreSQL database access

---

## Azure Resources

### Resource Group: `rg-zava-test`

| Resource Type | Name | Purpose |
|--------------|------|---------|
| Container Apps Environment | `cae-fquqgips` | Hosting environment for containerized apps |
| Container App (Agent) | `ca-agent-a-test` | Main agent service with UI |
| Container App (MCP) | `ca-mcp-a-test` | Database MCP server |
| Container Registry | `acrfquqgipsnwx` | Docker image storage |
| PostgreSQL Flexible Server | `psql-fquqgipsnw` | Database server |
| AI Services | `fdy-fquqgips` | Cognitive Services (GPT, Embeddings, Voice) |
| Application Insights | (via connection string) | Monitoring and telemetry |

---

## Container Apps

### 1. Agent Service: `ca-agent-a-test`

**Public URL:** `https://ca-agent-a-test.jollyground-8e1ed9c4.swedencentral.azurecontainerapps.io`

#### Container Configuration
- **Image:** `acrfquqgipsnwx.azurecr.io/zava-agent-service:latest`
- **CPU:** 1 core
- **Memory:** 2Gi
- **Port:** 8000
- **Host Binding:** `0.0.0.0:8000` ⚠️ CRITICAL - must not be `127.0.0.1`
- **Ingress:** External, HTTPS enabled
- **Min Replicas:** 1
- **Max Replicas:** 10 (default scaling)

#### Application Features
- **Chat Interface** - EventSource streaming to `/chat/stream`
- **Voice Assistant** - WebSocket to `/ws/voice` with Azure VoiceLive
- **Avatar Support** - Disabled (avatar_config = None)
- **File Serving** - Static files from `/static/`
- **Health Check** - `/health` endpoint

#### Endpoints
| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/` | GET | Main UI (index.html) |
| `/health` | GET | Health check |
| `/chat/stream` | GET/POST | Chat streaming (EventSource) |
| `/chat/clear` | DELETE | Clear chat session |
| `/ws/voice` | WebSocket | Voice assistant connection |
| `/agent/rls-users` | GET | Get RLS user list |
| `/files/{filename}` | GET | Serve generated files |
| `/static/*` | GET | Static assets |

#### RLS Users (Row Level Security)
```python
rls_users = {
    "00000000-0000-0000-0000-000000000000": "Head Office",
    "f47ac10b-58cc-4372-a567-0e02b2c3d479": "Seattle",
    "6ba7b810-9dad-11d1-80b4-00c04fd430c8": "Bellevue",
    "a1b2c3d4-e5f6-7890-abcd-ef1234567890": "Tacoma",
    "d8e9f0a1-b2c3-4567-8901-234567890abc": "Spokane",
    "3b9ac9fa-cd5e-4b92-a7f2-b8c1d0e9f2a3": "Everett",
    "e7f8a9b0-c1d2-3e4f-5678-90abcdef1234": "Redmond",
    "9c8b7a65-4321-fed0-9876-543210fedcba": "Kirkland",
    "2f4e6d8c-1a3b-5c7e-9f0a-b2d4f6e8c0a2": "Online",
}
```

---

### 2. MCP Server: `ca-mcp-a-test`

**Internal URL:** `https://ca-mcp-a-test.jollyground-8e1ed9c4.swedencentral.azurecontainerapps.io/mcp`

#### Container Configuration
- **Image:** `acrfquqgipsnwx.azurecr.io/zava-mcp-server:latest`
- **CPU:** 0.5 core
- **Memory:** 1Gi
- **Port:** 8000
- **Ingress:** External, HTTPS enabled

#### MCP Tools Available
1. `get_multiple_table_schemas` - Get database table schemas
2. `execute_sales_query` - Execute SQL queries with RLS filtering
3. `get_current_utc_date` - Get current UTC timestamp
4. `semantic_search_products` - Search products by description embeddings

---

## Database

### PostgreSQL Flexible Server: `psql-fquqgipsnw`

**FQDN:** `psql-fquqgipsnw.postgres.database.azure.com`  
**Port:** 5432  
**Version:** PostgreSQL 16  
**Tier:** Burstable  
**Storage:** 32 GB  

#### Connection String
```
postgresql://[USER]:[PASSWORD]@psql-fquqgipsnw.postgres.database.azure.com:5432/zava?sslmode=require
```

⚠️ **Password Note:** Password is URL-encoded in connection string

#### Database: `zava`
**Schema:** `retail`

#### Tables (10)
1. `categories` - Product categories
2. `customers` - Customer information
3. `inventory` - Stock levels
4. `order_items` - Order line items
5. `orders` - Order headers (197,665 total rows)
6. `product_description_embeddings` - Text embeddings for search
7. `product_image_embeddings` - Image embeddings
8. `product_types` - Product type taxonomy
9. `products` - Product catalog
10. `stores` - Store locations (9 stores)

#### Database Users & Roles

| Role | Type | Permissions | BYPASSRLS |
|------|------|-------------|-----------|
| `zavaadmin` | Owner | Full access | **false** ✅ |
| `ca-mcp-a-test` | Service | arwd on retail | false |
| `ca-agent-a-test` | Service | arwd on retail | false |

**CRITICAL:** `zavaadmin` must have `rolbypassrls=false` for RLS to work!

#### Row Level Security (RLS)

**Policy Name:** Based on `app.current_rls_user_id`

```sql
-- Example: Filter orders by store
SELECT * FROM retail.orders 
WHERE store_id = (SELECT current_setting('app.current_rls_user_id')::uuid);
```

**Test Results:**
- Without RLS filter: 197,665 rows
- With RLS (Bellevue): 36,666 rows ✅

---

## AI Services

### Azure AI Services: `fdy-fquqgips`

**Endpoint:** `https://fdy-fquqgips.cognitiveservices.azure.com/`  
**Kind:** AIServices (Multi-service)  
**Location:** Sweden Central  

#### Services Enabled

1. **Azure OpenAI Service**
   - Endpoint: `https://fdy-fquqgips.openai.azure.com`
   - Models:
     - `gpt-4o-mini` - Chat completion
     - `text-embedding-3-small` - Embeddings
     - `gpt-realtime` - Real-time voice

2. **Azure AI VoiceLive (Speech Service)**
   - Endpoint: `https://fdy-fquqgips.cognitiveservices.azure.com/openai/realtime?api-version=2024-10-01-preview&deployment=gpt-realtime`
   - Voice: `pl-PL-ZofiaNeural` (Polish, female)
   - Model: `gpt-realtime`
   - Audio Format: 24kHz PCM16 mono

3. **Azure AI Foundry Project**
   - Project Endpoint: `https://fdy-fquqgips.services.ai.azure.com/api/projects/prj-fquqgips`
   - Used for: Agent creation, thread management

---

## Networking

### Container Apps Environment: `cae-fquqgips`

**Default Domain:** `jollyground-8e1ed9c4.swedencentral.azurecontainerapps.io`  
**Environment ID:** `/subscriptions/dea18f74-90bb-4159-a155-85edf2532e08/resourceGroups/rg-zava-test/providers/Microsoft.App/managedEnvironments/cae-fquqgips`

### Public Endpoints

| Service | URL |
|---------|-----|
| Agent Service UI | https://ca-agent-a-test.jollyground-8e1ed9c4.swedencentral.azurecontainerapps.io |
| Agent Health | https://ca-agent-a-test.jollyground-8e1ed9c4.swedencentral.azurecontainerapps.io/health |
| MCP Server | https://ca-mcp-a-test.jollyground-8e1ed9c4.swedencentral.azurecontainerapps.io/mcp |

### Internal Communication

- **Agent → MCP:** HTTPS via public URL (MCP_SERVER_URL)
- **Agent → PostgreSQL:** Direct connection on port 5432
- **Agent → AI Services:** HTTPS via Azure backbone
- **MCP → PostgreSQL:** Direct connection on port 5432

---

## Security & Authentication

### Authentication Methods

#### Azure Entra ID (Managed Identity)
**Status:** **ENABLED** ✅  
**Implementation:**
- Container Apps use **System-Assigned Managed Identity**
- PostgreSQL connection strings have NO password
- Code automatically detects password-less connection and uses Azure AD tokens
- Managed Identity users created in PostgreSQL: `ca-agent-a-test`, `ca-mcp-a-test`
- Token refresh handled automatically by Azure SDK

**How it works:**
1. Container App requests Azure AD token for PostgreSQL (`oss-rdbms` resource)
2. Token used as password for database connection
3. PostgreSQL validates token and maps to Managed Identity user
4. User has `zava_agent` role with RLS enforcement

#### Password Authentication
**Status:** **FALLBACK ONLY** (for local development)  
**Admin User:** `zavaadmin` (for deployment scripts)  
**SSL Mode:** `require` (mandatory TLS)

### API Keys

1. **Azure VoiceLive API Key:** `[REDACTED - stored in Azure Key Vault or env vars]`
2. **Application Insights Key:** `[REDACTED - in connection string]`

### Firewall Rules

**PostgreSQL:** Must allow Container Apps subnet (configured in Azure)  
**Container Apps:** Public ingress enabled with HTTPS

---

## Environment Variables

### Agent Service (`ca-agent-a-test`)

| Variable | Value | Purpose |
|----------|-------|---------|
| `PROJECT_ENDPOINT` | `https://fdy-fquqgips.services.ai.azure.com/api/projects/prj-fquqgips` | AI Foundry Project |
| `MCP_SERVER_URL` | `https://ca-mcp-a-test.jollyground-8e1ed9c4.swedencentral.azurecontainerapps.io/mcp` | MCP Server endpoint |
| `POSTGRES_URL` | `postgresql://psql-fquqgipsnw.postgres.database.azure.com:5432/zava?sslmode=require` | Database (Managed Identity auth) |
| `GPT_MODEL_DEPLOYMENT_NAME` | `gpt-4o-mini` | Chat model |
| `EMBEDDING_MODEL_DEPLOYMENT_NAME` | `text-embedding-3-small` | Embeddings model |
| `AZURE_VOICELIVE_ENDPOINT` | `https://fdy-fquqgips.cognitiveservices.azure.com/openai/realtime?api-version=2024-10-01-preview&deployment=gpt-realtime` | VoiceLive endpoint |
| `AZURE_VOICELIVE_API_KEY` | `[REDACTED]` | VoiceLive auth |
| `VOICELIVE_MODEL` | `gpt-realtime` | Voice model |
| `VOICELIVE_VOICE` | `pl-PL-ZofiaNeural` | Polish voice |
| `APPLICATIONINSIGHTS_CONNECTION_STRING` | `InstrumentationKey=f679ba01-1d15-4769-abf9-053be91b29aa;...` | Monitoring |

**Note:** No password in POSTGRES_URL - uses Azure Managed Identity for authentication.

### MCP Server (`ca-mcp-a-test`)

| Variable | Value | Purpose |
|----------|-------|---------|
| `POSTGRES_URL` | `postgresql://psql-fquqgipsnw.postgres.database.azure.com:5432/zava?sslmode=require` | Database (Managed Identity auth) |
| `PROJECT_ENDPOINT` | `https://fdy-fquqgips.services.ai.azure.com/api/projects/prj-fquqgips` | AI Foundry Project |
| `EMBEDDING_MODEL_DEPLOYMENT` | `text-embedding-3-small` | For semantic search |
| `PORT` | `8000` | Server port |
| `APPLICATIONINSIGHTS_CONNECTION_STRING` | `InstrumentationKey=[REDACTED];...` | Monitoring |

**Note:** No password in POSTGRES_URL - uses Azure Managed Identity for authentication.

---

## Deployment Information

### Container Registry: `acrfquqgipsnwx`

**Login Server:** `acrfquqgipsnwx.azurecr.io`  
**SKU:** Basic  

#### Docker Images

1. **Agent Service**
   - Image: `acrfquqgipsnwx.azurecr.io/zava-agent-service:latest`
   - Latest Digest: `sha256:9240f1f47d6615717865a68665586ffe53a4b667967bdffe6fa26bf9c72099fc`
   - Build Date: 2025-11-07
   - Base: `python:3.13-slim-bookworm`

2. **MCP Server**
   - Image: `acrfquqgipsnwx.azurecr.io/zava-mcp-server:latest`
   - Base: `python:3.13-slim-bookworm`

### Build & Deploy Commands

```bash
# Agent Service
cd /workspace/extracted-apps/zava-apps/agent-service
docker build -t acrfquqgipsnwx.azurecr.io/zava-agent-service:latest .
docker push acrfquqgipsnwx.azurecr.io/zava-agent-service:latest
az containerapp update --name ca-agent-a-test --resource-group rg-zava-test \
  --image acrfquqgipsnwx.azurecr.io/zava-agent-service:latest

# MCP Server
cd /workspace/extracted-apps/zava-apps/mcp-server
docker build -t acrfquqgipsnwx.azurecr.io/zava-mcp-server:latest .
docker push acrfquqgipsnwx.azurecr.io/zava-mcp-server:latest
az containerapp update --name ca-mcp-a-test --resource-group rg-zava-test \
  --image acrfquqgipsnwx.azurecr.io/zava-mcp-server:latest
```

### Source Code Locations

**Working Docker Image (Reference):**
```
acrzavaagent28102025.azurecr.io/tauron-agent-service:20251030-marta
```
- Used as source for file recovery
- Extracted to: `/tmp/working-image/`

**Current Workspace:**
```
/workspace/extracted-apps/zava-apps/
├── agent-service/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── workshop/
│   │   ├── app.py (FastAPI main)
│   │   ├── voice_assistant.py (VoiceLive integration)
│   │   ├── chat_manager.py (Agent chat logic)
│   │   ├── config.py (Environment config)
│   │   ├── utilities.py (Helpers)
│   │   ├── static/
│   │   │   ├── index.html (Main UI)
│   │   │   ├── styles.css (Blue theme)
│   │   │   ├── chat.js (Chat logic)
│   │   │   └── ... (favicons, avatar SVG)
│   │   └── instructions/
│   │       └── mcp_server_tools_with_semantic_search.txt
│   └── shared/ (shared utilities)
└── mcp-server/
    ├── Dockerfile
    ├── requirements.txt
    └── mcp_server/
        └── mcp_server_sales_analysis.py
```

---

## Application Architecture

### System Flow

```
┌─────────────────┐
│   User Browser  │
│  (Chat + Voice) │
└────────┬────────┘
         │ HTTPS
         ▼
┌─────────────────────────────────────┐
│  Agent Service (ca-agent-a-test)    │
│  - FastAPI app.py                   │
│  - Port: 8000 (0.0.0.0)             │
│  - Voice Assistant (WebSocket)      │
│  - Chat Manager (EventSource)       │
└─┬───────────────────┬───────────────┘
  │                   │
  │ HTTPS            │ HTTPS
  ▼                   ▼
┌────────────────┐  ┌──────────────────────┐
│  MCP Server    │  │  Azure AI Services   │
│  (ca-mcp-a     │  │  (fdy-fquqgips)      │
│   -test)       │  │  - GPT-4o-mini       │
│  - SQL Tools   │  │  - Embeddings        │
│  - Semantic    │  │  - VoiceLive         │
│    Search      │  │  - AI Foundry        │
└───────┬────────┘  └──────────────────────┘
        │
        │ PostgreSQL
        ▼
┌─────────────────────────────────────┐
│  PostgreSQL (psql-fquqgipsnw)       │
│  - Database: zava                   │
│  - Schema: retail                   │
│  - RLS Enabled (zavaadmin)          │
│  - 10 tables, 9 stores              │
└─────────────────────────────────────┘
```

### Request Flow Examples

#### Chat Request
1. User types message → POST `/chat/stream`
2. Agent Service creates thread with `rls_user_id`
3. Agent calls MCP Server with `execute_sales_query`
4. MCP Server sets `app.current_rls_user_id` → executes query
5. PostgreSQL applies RLS policy → filters by store
6. Results → MCP → Agent → EventSource stream → User

#### Voice Request
1. User speaks → WebSocket `/ws/voice`
2. Audio PCM16 → VoiceAssistant.send_audio()
3. Azure VoiceLive transcription + GPT Realtime
4. Tool call: `send_to_database("query")`
5. Chat Manager processes query (same as above)
6. Response → VoiceLive TTS → Audio → User

---

## UI Configuration

### Branding

- **Application Name:** Asystent Sprzedaży
- **Assistant Name:** Emilka
- **Color Scheme:** Blue (#1e88e5, #1565c0)
- **Language:** Polish (pl-PL)
- **Voice:** pl-PL-ZofiaNeural

### Previous Branding (Replaced)
- ❌ Tauron Asystent Energetyczny
- ❌ Marta
- ❌ Pink/Magenta (#F8017B, #C8015F)

---

## Critical Configuration Notes

### ⚠️ IMPORTANT - Must Remember

1. **uvicorn Host Binding**
   ```python
   # CORRECT (in app.py line 622):
   uvicorn.run(app, host="0.0.0.0", port=8000)
   
   # WRONG - causes "PortIsLoopback" error:
   uvicorn.run(app, host="127.0.0.1", port=8000)
   ```

2. **PostgreSQL RLS Enforcement**
   ```sql
   -- MUST be false for RLS to work:
   ALTER ROLE zavaadmin NOBYPASSRLS;
   
   -- Verify:
   SELECT rolname, rolbypassrls FROM pg_roles WHERE rolname = 'zavaadmin';
   -- Should show: zavaadmin | f
   ```

3. **Password URL Encoding**
   ```
   Raw: [PASSWORD]
   Encoded: [URL_ENCODED_PASSWORD]
   Note: $ character must be encoded as %24
   ```

4. **AI Foundry Project Endpoint**
   ```
   CORRECT: https://fdy-fquqgips.services.ai.azure.com/api/projects/prj-fquqgips
   WRONG:   https://fdy-fquqgips.cognitiveservices.azure.com
   ```

5. **Working File Sources**
   - If UI breaks, restore from: `/tmp/working-image/static/`
   - Reference Docker image: `acrzavaagent28102025.azurecr.io/tauron-agent-service:20251030-marta`

---

## Monitoring & Logs

### Application Insights

**Connection String:**
```
InstrumentationKey=[REDACTED];
IngestionEndpoint=https://swedencentral-0.in.applicationinsights.azure.com/;
LiveEndpoint=https://swedencentral.livediagnostics.monitor.azure.com/;
ApplicationId=[REDACTED]
```

### View Logs

```bash
# Agent Service logs (last 50 lines)
az containerapp logs show --name ca-agent-a-test \
  --resource-group rg-zava-test --tail 50

# MCP Server logs
az containerapp logs show --name ca-mcp-a-test \
  --resource-group rg-zava-test --tail 50

# Follow logs in real-time
az containerapp logs show --name ca-agent-a-test \
  --resource-group rg-zava-test --follow
```

### Health Checks

```bash
# Agent Service
curl https://ca-agent-a-test.jollyground-8e1ed9c4.swedencentral.azurecontainerapps.io/health
# Expected: "Agent service is healthy"

# RLS Users
curl https://ca-agent-a-test.jollyground-8e1ed9c4.swedencentral.azurecontainerapps.io/agent/rls-users
# Expected: JSON with 9 users
```

---

## Version History

| Date | Version | Changes |
|------|---------|---------|
| 2025-11-07 | 1.0 | Initial production deployment |
| 2025-11-07 | 1.1 | Fixed RLS enforcement (NOBYPASSRLS) |
| 2025-11-07 | 1.2 | Fixed AI Foundry Project endpoint |
| 2025-11-07 | 1.3 | Implemented Managed Identity code (disabled) |
| 2025-11-07 | 1.4 | Voice assistant recovery from Docker image |
| 2025-11-07 | 1.5 | Fixed uvicorn host binding (0.0.0.0) |
| 2025-11-07 | 1.6 | Rebranding: Emilka, Asystent Sprzedaży, Blue theme |

---

## Quick Reference Commands

```bash
# Connect to PostgreSQL
PGPASSWORD='[PASSWORD]' psql -h psql-fquqgipsnw.postgres.database.azure.com \
  -U zavaadmin -d zava -p 5432 -h psql-fquqgipsnw.postgres.database.azure.com \
  -U zavaadmin -d zava -p 5432

# Test RLS
psql> SET app.current_rls_user_id = '6ba7b810-9dad-11d1-80b4-00c04fd430c8';
psql> SELECT COUNT(*) FROM retail.orders;  -- Should show filtered count
```

### Container Management
```bash
# Restart agent
az containerapp revision restart --name ca-agent-a-test \
  --resource-group rg-zava-test

# Scale up
az containerapp update --name ca-agent-a-test \
  --resource-group rg-zava-test --min-replicas 2 --max-replicas 10

# Get revisions
az containerapp revision list --name ca-agent-a-test \
  --resource-group rg-zava-test -o table
```

### Environment Variables Update
```bash
# Update single variable
az containerapp update --name ca-agent-a-test \
  --resource-group rg-zava-test \
  --set-env-vars "VOICELIVE_VOICE=pl-PL-ZofiaNeural"

# Remove variable
az containerapp update --name ca-agent-a-test \
  --resource-group rg-zava-test \
  --remove-env-vars "test"
```

---

## Support & Troubleshooting

### Common Issues

1. **"PortIsLoopback" error**
   - Fix: Ensure `uvicorn.run(app, host="0.0.0.0", port=8000)`

2. **RLS not filtering**
   - Check: `SELECT rolbypassrls FROM pg_roles WHERE rolname = 'zavaadmin';`
   - Fix: `ALTER ROLE zavaadmin NOBYPASSRLS;`

3. **Agent creation fails with 404**
   - Check: PROJECT_ENDPOINT uses `.services.ai.azure.com` not `.cognitiveservices.azure.com`

4. **Voice assistant not connecting**
   - Check: WebSocket endpoint `/ws/voice` is accessible
   - Check: AZURE_VOICELIVE_ENDPOINT and API_KEY are set

5. **UI broken/corrupted**
   - Restore from: `cp /tmp/working-image/static/* .../workshop/static/`
   - Reference image: `acrzavaagent28102025.azurecr.io/tauron-agent-service:20251030-marta`

---

## Contact & Resources

**Azure Portal:** https://portal.azure.com  
**Subscription:** dea18f74-90bb-4159-a155-85edf2532e08  
**Resource Group:** https://portal.azure.com/#@/resource/subscriptions/dea18f74-90bb-4159-a155-85edf2532e08/resourceGroups/rg-zava-test

**Documentation:**
- Azure Container Apps: https://learn.microsoft.com/azure/container-apps/
- Azure AI Services: https://learn.microsoft.com/azure/ai-services/
- PostgreSQL Flexible Server: https://learn.microsoft.com/azure/postgresql/flexible-server/
- Model Context Protocol: https://modelcontextprotocol.io/

---

*This configuration document was auto-generated and should be kept updated with environment changes.*
