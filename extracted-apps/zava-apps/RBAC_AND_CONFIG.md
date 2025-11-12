# RBAC Configuration & Environment Variables

Complete documentation of access control, permissions, and environment configuration for Zava Agent applications.

## 📋 Overview

This document covers:
- ✅ Managed Identity configuration for both Container Apps
- ✅ RBAC role assignments for Azure AI Foundry access
- ✅ PostgreSQL authentication methods
- ✅ Environment variables configuration
- ✅ Application Insights integration

---

## 🔐 Managed Identity Configuration

### MCP Server Container App

**Identity Type**: System-assigned Managed Identity

```bicep
identity: {
  type: 'SystemAssigned'
}
```

**Permissions Granted**:
- ✅ **Cognitive Services User** - Access to AI Foundry Cognitive Services
- ✅ **Cognitive Services OpenAI User** - Access to GPT and embedding models
- ✅ PostgreSQL database access (via connection string with username/password)

**Principal ID**: Auto-generated and exported as `mcpServerPrincipalId`

### Agent Service Container App

**Identity Type**: System-assigned Managed Identity

```bicep
identity: {
  type: 'SystemAssigned'
}
```

**Permissions Granted**:
- ✅ **Cognitive Services User** - Access to AI Foundry Cognitive Services
- ✅ **Cognitive Services OpenAI User** - Access to GPT and embedding models
- ✅ PostgreSQL database access (via connection string with username/password)

**Principal ID**: Auto-generated and exported as `agentServicePrincipalId`

---

## 🎫 RBAC Role Assignments

Automated via `infra/modules/rbac-assignments.bicep` module.

### Built-in Azure Roles Used

| Role Name | Role ID | Purpose |
|-----------|---------|---------|
| Cognitive Services User | `a97b65f3-24c7-4388-baec-2e87135dc908` | Read access to Cognitive Services |
| Cognitive Services OpenAI User | `5e0bd9bd-7b93-4f28-af87-19fc36ad61bd` | Access to OpenAI models |

### Role Assignments Matrix

| Principal | Resource | Role | Scope |
|-----------|----------|------|-------|
| MCP Server MI | Cognitive Services Account | Cognitive Services User | Account level |
| MCP Server MI | Cognitive Services Account | Cognitive Services OpenAI User | Account level |
| Agent Service MI | Cognitive Services Account | Cognitive Services User | Account level |
| Agent Service MI | Cognitive Services Account | Cognitive Services OpenAI User | Account level |

### Bicep Implementation

```bicep
// Grant MCP Server access to Cognitive Services
resource mcpCognitiveServicesRoleAssignment 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(mcpServerPrincipalId, cognitiveServices.id, cognitiveServicesUserRoleId)
  scope: cognitiveServices
  properties: {
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', cognitiveServicesUserRoleId)
    principalId: mcpServerPrincipalId
    principalType: 'ServicePrincipal'
  }
}
```

**Deployment**: RBAC module is deployed after Container Apps are created, ensuring Principal IDs exist.

---

## 🗄️ PostgreSQL Database Access

### Authentication Method

**Current**: Username/Password authentication via connection string

```
postgresql://{username}@{servername}:{password}@{fqdn}:5432/{database}?sslmode=require
```

### Connection String Components

- **Username**: `{postgresAdminUsername}@{postgresServerName}`
- **Password**: Secure parameter from `azd env` or deployment
- **Host**: `{postgresServerFqdn}` (e.g., `psql-zava-dev-abc123.postgres.database.azure.com`)
- **Port**: `5432` (default PostgreSQL port)
- **Database**: `zava` (created automatically)
- **SSL Mode**: `require` (enforced TLS/SSL)

### Firewall Rules

Configured in `infra/modules/postgresql.bicep`:

1. **Azure Services Rule** - Allows access from Azure services (0.0.0.0)
2. **All IPs Rule** (Development) - Allows access from any IP (0.0.0.0 - 255.255.255.255)

> **⚠️ Production**: Remove "All IPs" rule and restrict to specific IP ranges or use Private Link.

### Future Enhancement: Managed Identity for PostgreSQL

To use Managed Identity with PostgreSQL (recommended for production):

1. Enable Azure AD authentication on PostgreSQL server
2. Grant Container App managed identities database roles
3. Use connection string without password:
   ```
   postgresql://{principalId}@{servername}@{fqdn}:5432/{database}?sslmode=require
   ```

---

## 🌍 Environment Variables Configuration

### MCP Server Environment Variables

| Variable Name | Source | Type | Description |
|---------------|--------|------|-------------|
| `POSTGRES_URL` | Secret | Connection String | PostgreSQL connection string |
| `APPLICATIONINSIGHTS_CONNECTION_STRING` | Secret | Connection String | Application Insights telemetry |
| `PORT` | Value | String | HTTP port (8001) |

**Bicep Configuration**:
```bicep
env: [
  {
    name: 'POSTGRES_URL'
    secretRef: 'postgres-url'
  }
  {
    name: 'APPLICATIONINSIGHTS_CONNECTION_STRING'
    secretRef: 'appinsights-connection-string'
  }
  {
    name: 'PORT'
    value: '8001'
  }
]
```

### Agent Service Environment Variables

| Variable Name | Source | Type | Description |
|---------------|--------|------|-------------|
| `PROJECT_ENDPOINT` | Secret | URL | AI Foundry project endpoint |
| `GPT_MODEL_DEPLOYMENT_NAME` | Secret | String | GPT model name (gpt-4o-mini) |
| `EMBEDDING_MODEL_DEPLOYMENT_NAME` | Secret | String | Embedding model name |
| `POSTGRES_URL` | Secret | Connection String | PostgreSQL connection string |
| `APPLICATIONINSIGHTS_CONNECTION_STRING` | Secret | Connection String | Application Insights telemetry |
| `MCP_SERVER_URL` | Value | URL | MCP Server endpoint |
| `AZURE_VOICELIVE_ENDPOINT` | Secret | URL | Voice Live endpoint (optional) |
| `AZURE_VOICELIVE_API_KEY` | Secret | String | Voice Live API key (optional) |
| `VOICELIVE_MODEL` | Value | String | Voice model (gpt-realtime) |
| `VOICELIVE_VOICE` | Value | String | Voice name (en-US-AvaNeural) |
| `PORT` | Value | String | HTTP port (8006) |
| `DISABLE_DEV_TUNNEL` | Value | Boolean | Disable dev tunnel (true) |

**Bicep Configuration**:
```bicep
env: [
  {
    name: 'PROJECT_ENDPOINT'
    secretRef: 'project-endpoint'
  }
  {
    name: 'GPT_MODEL_DEPLOYMENT_NAME'
    secretRef: 'gpt-model-deployment-name'
  }
  {
    name: 'EMBEDDING_MODEL_DEPLOYMENT_NAME'
    secretRef: 'embedding-model-deployment-name'
  }
  {
    name: 'POSTGRES_URL'
    secretRef: 'postgres-url'
  }
  {
    name: 'APPLICATIONINSIGHTS_CONNECTION_STRING'
    secretRef: 'appinsights-connection-string'
  }
  {
    name: 'MCP_SERVER_URL'
    value: mcpServerUrl
  }
  // ... additional voice variables
]
```

---

## 📊 Application Insights Integration

### Configuration

**Resource**: Application Insights component created in `container-apps-env.bicep`

```bicep
resource applicationInsights 'Microsoft.Insights/components@2020-02-02' = {
  name: appInsightsName
  location: location
  tags: tags
  kind: 'web'
  properties: {
    Application_Type: 'web'
    WorkspaceResourceId: logAnalytics.id
    IngestionMode: 'LogAnalytics'
    publicNetworkAccessForIngestion: 'Enabled'
    publicNetworkAccessForQuery: 'Enabled'
  }
}
```

### Outputs Available

- `applicationInsightsConnectionString` - Full connection string for telemetry
- `applicationInsightsInstrumentationKey` - Legacy instrumentation key

### Data Collection

**Automatic**:
- HTTP requests and responses
- Dependencies (database calls, external APIs)
- Exceptions and errors
- Performance metrics
- Custom events (if instrumented in code)

**Log Analytics**:
- All telemetry data flows to Log Analytics workspace
- Retention: 30 days (configurable)
- Query with Kusto Query Language (KQL)

### Monitoring Queries

Access via Azure Portal > Application Insights > Logs

**Example Queries**:

```kusto
// Failed requests
requests
| where success == false
| summarize count() by name, resultCode

// Performance by operation
requests
| summarize avg(duration) by name
| order by avg_duration desc

// Database dependency calls
dependencies
| where type == "SQL"
| summarize count() by name, success
```

---

## 🔒 Secrets Management

### Container Apps Secrets

Secrets are stored securely in Container Apps configuration:

```bicep
secrets: [
  {
    name: 'postgres-url'
    value: postgresUrl
  }
  {
    name: 'appinsights-connection-string'
    value: applicationInsightsConnectionString
  }
  {
    name: 'project-endpoint'
    value: projectEndpoint
  }
  // ... additional secrets
]
```

### Security Best Practices

✅ **Implemented**:
- Secrets marked with `@secure()` decorator in Bicep
- Connection strings not exposed in outputs
- System-assigned managed identities (no credentials to manage)
- TLS/SSL enforced for all connections
- Secrets stored in Container Apps (not environment variables)

⚠️ **Recommended for Production**:
- Use Azure Key Vault for secret storage
- Enable Key Vault references in Container Apps
- Rotate credentials regularly
- Implement Azure Private Link for database
- Use Managed Identity for PostgreSQL (eliminate passwords)

---

## 🧪 Testing Access & Permissions

### Verify Managed Identity

```bash
# Get MCP Server principal ID
az containerapp show \
  --name ca-mcp-server-dev-* \
  --resource-group rg-zava-agent \
  --query identity.principalId -o tsv

# Get Agent Service principal ID
az containerapp show \
  --name ca-agent-service-dev-* \
  --resource-group rg-zava-agent \
  --query identity.principalId -o tsv
```

### Verify RBAC Assignments

```bash
# List role assignments for Cognitive Services
az role assignment list \
  --scope /subscriptions/{subscription-id}/resourceGroups/rg-zava-agent/providers/Microsoft.CognitiveServices/accounts/cog-zava-dev-* \
  --output table
```

### Test Database Connection

```bash
# From MCP Server container
az containerapp exec \
  --name ca-mcp-server-dev-* \
  --resource-group rg-zava-agent \
  --command "psql \$POSTGRES_URL -c 'SELECT version();'"
```

### Test AI Model Access

```bash
# Check if models are accessible
curl https://{agent-service-url}/health
```

### Test Application Insights

```bash
# Check if telemetry is flowing
az monitor app-insights metrics show \
  --app appi-zava-dev-* \
  --resource-group rg-zava-agent \
  --metric requests/count
```

---

## 🐛 Troubleshooting

### Issue: "Access Denied" to AI Models

**Symptoms**: HTTP 403 errors when calling OpenAI models

**Solution**:
1. Verify RBAC assignments exist:
   ```bash
   az role assignment list --assignee {principal-id}
   ```
2. Wait 5-10 minutes for RBAC propagation
3. Restart Container App:
   ```bash
   az containerapp revision restart \
     --name ca-agent-service-dev-* \
     --resource-group rg-zava-agent
   ```

### Issue: Database Connection Failures

**Symptoms**: "connection refused" or "SSL required" errors

**Solution**:
1. Verify firewall rules allow Container Apps
2. Check connection string format includes `?sslmode=require`
3. Verify database is running:
   ```bash
   az postgres flexible-server show \
     --name psql-zava-dev-* \
     --resource-group rg-zava-agent
   ```

### Issue: Application Insights Not Receiving Data

**Symptoms**: No telemetry in Application Insights

**Solution**:
1. Verify connection string is set correctly
2. Check Container App logs:
   ```bash
   az containerapp logs show \
     --name ca-agent-service-dev-* \
     --resource-group rg-zava-agent \
     --tail 100
   ```
3. Verify network connectivity to Application Insights endpoint

---

## 📚 Additional Resources

- [Azure Managed Identities](https://learn.microsoft.com/azure/active-directory/managed-identities-azure-resources/)
- [Azure RBAC Documentation](https://learn.microsoft.com/azure/role-based-access-control/)
- [Container Apps Managed Identity](https://learn.microsoft.com/azure/container-apps/managed-identity)
- [Application Insights Overview](https://learn.microsoft.com/azure/azure-monitor/app/app-insights-overview)
- [PostgreSQL Flexible Server Security](https://learn.microsoft.com/azure/postgresql/flexible-server/concepts-security)

---

**Last Updated**: 2025-01-21  
**Version**: 2.0  
**Status**: Production Ready
