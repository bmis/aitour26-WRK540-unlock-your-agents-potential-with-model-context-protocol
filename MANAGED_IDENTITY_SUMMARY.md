# Managed Identity Authentication - Implementation Summary

## Overview
Switched PostgreSQL authentication from password-based to Azure Managed Identity for enhanced security.

## Changes Made

### 1. Infrastructure (Bicep)
**File**: `extracted-apps/zava-apps/infra/modules/postgresql.bicep`
- ✅ Enabled System-Assigned Managed Identity on PostgreSQL server
- ✅ Enabled Azure Entra ID authentication (`authConfig.activeDirectoryAuth = 'Enabled'`)
- ✅ Kept password auth enabled during migration
- ✅ Removed password from connection string output (now: `postgresql://host:port/database?sslmode=require`)

### 2. Python Authentication Module
**Files**: 
- `extracted-apps/zava-apps/mcp-server/mcp_server/sales_analysis/azure_auth.py`
- `extracted-apps/zava-apps/agent-service/mcp_server/sales_analysis/azure_auth.py`

New `AzureAuthProvider` class:
- Async context manager for credential lifecycle
- `get_token()` method returns Azure AD access token
- Uses `DefaultAzureCredential` from `azure-identity` SDK
- PostgreSQL resource ID: `https://ossrdbms-aad.database.windows.net/.default`
- Graceful fallback if SDK not available

### 3. PostgreSQL Connection Logic
**Files**:
- `extracted-apps/zava-apps/mcp-server/mcp_server/sales_analysis/sales_analysis_postgres.py`
- `extracted-apps/zava-apps/agent-service/mcp_server/sales_analysis/sales_analysis_postgres.py`

Enhanced `create_pool()` method:
1. Checks `USE_MANAGED_IDENTITY=true` environment variable
2. If enabled, initializes `AzureAuthProvider` and acquires Azure AD token
3. Parses connection string to extract host, port, database
4. Uses token as password with Managed Identity username
5. Falls back to traditional password auth if token acquisition fails

Username mapping:
- MCP Server: `zava-mcp-server-mcp` (Container App Managed Identity name)
- Agent Service: `zava-agent-service-agent` (Container App Managed Identity name)

Updated `close_pool()` to properly cleanup auth provider.

### 4. Deployment Automation
**File**: `extracted-apps/zava-apps/hooks/postprovision.sh`

**Phase 3.5**: Configure PostgreSQL Azure AD Administrator
- Sets current user as Azure AD admin using `az postgres flexible-server ad-admin create`
- Required for token-based authentication

**Phase 3.6**: Create PostgreSQL Users for Managed Identities
- Acquires Azure AD token using `az account get-access-token --resource-type oss-rdbms`
- Connects to PostgreSQL with token authentication
- Creates database roles for Container App Managed Identities:
  - `CREATE ROLE "zava-mcp-server-mcp" WITH LOGIN`
  - `CREATE ROLE "zava-agent-service-agent" WITH LOGIN`
- Grants `zava_agent` role to both Managed Identity users
- Verifies role creation

**MCP Server Container App** (Phase 5):
- Added `USE_MANAGED_IDENTITY=true` to env vars (both update and create paths)

**Agent Service Container App** (Phase 5):
- Added `USE_MANAGED_IDENTITY=true` to env vars (both update and create paths)

### 5. Dependencies
**Already available**: `azure-identity==1.24.0` in `requirements.lock.txt`

## Authentication Flow

```
┌─────────────────────────────────────────────────────────────┐
│ Container App (System-Assigned Managed Identity)          │
└─────────────────────────────────────────────────────────────┘
                           │
                           │ 1. Request Azure AD token
                           ▼
┌─────────────────────────────────────────────────────────────┐
│ DefaultAzureCredential                                     │
│ - Uses Managed Identity automatically in Azure             │
│ - Resource: https://ossrdbms-aad.database.windows.net      │
└─────────────────────────────────────────────────────────────┘
                           │
                           │ 2. Return access token
                           ▼
┌─────────────────────────────────────────────────────────────┐
│ asyncpg.create_pool()                                      │
│ - user: "zava-mcp-server-mcp" (or "zava-agent-service")   │
│ - password: <Azure AD token>                               │
└─────────────────────────────────────────────────────────────┘
                           │
                           │ 3. Connect with token
                           ▼
┌─────────────────────────────────────────────────────────────┐
│ PostgreSQL Flexible Server                                 │
│ - Validates token with Azure Entra ID                      │
│ - Maps to database role (zava-mcp-server-mcp)             │
│ - Grants permissions via zava_agent role                   │
└─────────────────────────────────────────────────────────────┘
```

## Fallback Strategy
- If `USE_MANAGED_IDENTITY=false` or not set → uses password authentication
- If token acquisition fails → falls back to password authentication
- Graceful degradation ensures backward compatibility

## Testing Commands

After deployment with `azd up`:

```bash
# Check Container App logs for Managed Identity usage
az containerapp logs show \
  --name zava-mcp-server-mcp \
  --resource-group <RG_NAME> \
  --follow

# Look for: "✅ Using Managed Identity authentication for PostgreSQL"

# Verify PostgreSQL roles
psql "host=<POSTGRES_HOST> port=5432 dbname=zavadb user=<YOUR_EMAIL> sslmode=require" \
  -c "SELECT rolname, rolcanlogin FROM pg_roles WHERE rolname LIKE 'zava%' ORDER BY rolname;"

# Expected output:
#            rolname            | rolcanlogin 
# ------------------------------+-------------
#  zava-agent-service-agent     | t
#  zava-mcp-server-mcp          | t
#  zava_agent                   | f
#  zavaadmin                    | t
```

## Security Benefits
1. **No stored passwords**: Connection strings don't contain credentials
2. **Automatic token rotation**: Azure AD tokens expire and refresh automatically
3. **Centralized access control**: Managed in Azure Entra ID
4. **Audit trail**: All authentication attempts logged in Azure AD
5. **Least privilege**: Each Container App has its own database identity

## Files Changed
- ✅ `infra/modules/postgresql.bicep` - Entra ID authentication
- ✅ `hooks/postprovision.sh` - AD admin + MI user creation + env vars
- ✅ `mcp-server/mcp_server/sales_analysis/azure_auth.py` - New auth module
- ✅ `mcp-server/mcp_server/sales_analysis/sales_analysis_postgres.py` - MI support
- ✅ `agent-service/mcp_server/sales_analysis/azure_auth.py` - New auth module
- ✅ `agent-service/mcp_server/sales_analysis/sales_analysis_postgres.py` - MI support

## Next Steps
1. Deploy with `cd extracted-apps/zava-apps && azd up`
2. Monitor logs for "✅ Using Managed Identity authentication"
3. Verify RLS still works with token-based auth
4. After successful testing, can remove password auth fallback
