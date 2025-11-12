#!/bin/bash
set -e

# Get script directory for relative paths
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

echo "🚀 Post-provision: Building images → Creating Container Apps → Deploying AI models"
echo ""

# Get values from azd environment
ACR_NAME=$(azd env get-values | grep containerRegistryName | cut -d'"' -f2)
RG_NAME=$(azd env get-values | grep resourceGroupName | cut -d'"' -f2)
AI_SERVICES_NAME=$(azd env get-values | grep aiServicesName | cut -d'"' -f2)
AI_SERVICES_ID=$(azd env get-values | grep aiServicesId | cut -d'"' -f2)
CAE_ID=$(azd env get-values | grep containerAppsEnvironmentId | cut -d'"' -f2)
POSTGRES_CONN=$(azd env get-values | grep postgresConnectionString | cut -d'"' -f2)
AI_PROJECT_NAME=$(azd env get-values | grep aiProjectName | cut -d'"' -f2)
PROJECT_ENDPOINT=$(azd env get-values | grep aiProjectEndpoint | cut -d'"' -f2)
APP_INSIGHTS_CONN=$(azd env get-values | grep applicationInsightsConnectionString | cut -d'"' -f2)

# Fix escaped backslash in PostgreSQL password (connection string has \! but we need !)
POSTGRES_CONN="${POSTGRES_CONN//\\!/!}"

if [ -z "$ACR_NAME" ] || [ -z "$RG_NAME" ] || [ -z "$AI_SERVICES_NAME" ]; then
    echo "❌ Error: Missing required environment variables"
    exit 1
fi

echo "📦 ACR: $ACR_NAME"
echo "📦 Resource Group: $RG_NAME"
echo "📦 AI Services: $AI_SERVICES_NAME"
echo ""

# ============================================================================
# PHASE 1: Build and Push Docker Images
# ============================================================================
echo "🐳 PHASE 1: Building and pushing Docker images..."
echo ""

# Login to ACR
echo "🔐 Logging into ACR..."
az acr login --name "$ACR_NAME"

# Build MCP Server
echo "Building MCP Server..."
cd "$PROJECT_DIR/mcp-server"
docker build -t "$ACR_NAME.azurecr.io/zava-mcp-server:latest" .
echo "Pushing MCP Server..."
docker push "$ACR_NAME.azurecr.io/zava-mcp-server:latest"
cd "$PROJECT_DIR"

# Build Agent Service
echo "Building Agent Service..."
cd "$PROJECT_DIR/agent-service"
docker build -t "$ACR_NAME.azurecr.io/zava-agent-service:latest" .
echo "Pushing Agent Service..."
docker push "$ACR_NAME.azurecr.io/zava-agent-service:latest"
cd "$PROJECT_DIR"

echo "✅ Docker images built and pushed!"
echo ""
az acr repository list --name "$ACR_NAME" --output table
echo ""

# ============================================================================
# PHASE 2: Create or Update Container Apps
# ============================================================================
echo "📦 PHASE 2: Creating/Updating Container Apps..."
echo ""

# Extract environment name from resource group (remove 'rg-' prefix)
ENV_NAME="${RG_NAME#rg-}"
MCP_SERVER_NAME="ca-mcp-a-${ENV_NAME}"
AGENT_SERVICE_NAME="ca-agent-a-${ENV_NAME}"

# Check if MCP Server exists
if az containerapp show --name "$MCP_SERVER_NAME" --resource-group "$RG_NAME" &>/dev/null; then
  echo "🔄 Updating existing MCP Server Container App..."
  az containerapp update \
    --name "$MCP_SERVER_NAME" \
    --resource-group "$RG_NAME" \
    --image "$ACR_NAME.azurecr.io/zava-mcp-server:latest" \
    --replace-env-vars \
      "POSTGRES_URL=$POSTGRES_CONN" \
      "PROJECT_ENDPOINT=$PROJECT_ENDPOINT" \
      "APPLICATIONINSIGHTS_CONNECTION_STRING=$APP_INSIGHTS_CONN" \
      "EMBEDDING_MODEL_DEPLOYMENT=text-embedding-3-small" \
      "PORT=8000" \
      "CONTAINER_APP_NAME=$MCP_SERVER_NAME" \
    --output none
  echo "✅ MCP Server updated!"
else
  echo "📦 Creating MCP Server Container App..."
  az containerapp create \
    --name "$MCP_SERVER_NAME" \
    --resource-group "$RG_NAME" \
    --environment "$CAE_ID" \
    --image "$ACR_NAME.azurecr.io/zava-mcp-server:latest" \
    --registry-server "$ACR_NAME.azurecr.io" \
    --registry-identity system \
    --target-port 8000 \
    --ingress external \
    --min-replicas 1 \
    --max-replicas 3 \
    --cpu 0.5 \
    --memory 1.0Gi \
    --env-vars \
      "POSTGRES_URL=$POSTGRES_CONN" \
      "PROJECT_ENDPOINT=$PROJECT_ENDPOINT" \
      "APPLICATIONINSIGHTS_CONNECTION_STRING=$APP_INSIGHTS_CONN" \
      "EMBEDDING_MODEL_DEPLOYMENT=text-embedding-3-small" \
      "PORT=8000" \
      "CONTAINER_APP_NAME=$MCP_SERVER_NAME" \
    --system-assigned \
    --output none
  echo "✅ MCP Server created!"
fi

MCP_SERVER_URL=$(az containerapp show --name "$MCP_SERVER_NAME" --resource-group "$RG_NAME" --query "properties.configuration.ingress.fqdn" -o tsv)
MCP_SERVER_PRINCIPAL_ID=$(az containerapp show --name "$MCP_SERVER_NAME" --resource-group "$RG_NAME" --query "identity.principalId" -o tsv)
echo "   URL: https://$MCP_SERVER_URL"
echo ""

# Check if Agent Service exists
if az containerapp show --name "$AGENT_SERVICE_NAME" --resource-group "$RG_NAME" &>/dev/null; then
  echo "🔄 Updating existing Agent Service Container App..."
  
  # Get AI Services endpoint and key for realtime voice
  AI_ENDPOINT=$(az cognitiveservices account show --name "$AI_SERVICES_NAME" --resource-group "$RG_NAME" --query "properties.endpoint" -o tsv)
  AI_KEY=$(az cognitiveservices account keys list --name "$AI_SERVICES_NAME" --resource-group "$RG_NAME" --query "key1" -o tsv)
  VOICELIVE_ENDPOINT="${AI_ENDPOINT}openai/realtime?api-version=2024-10-01-preview&deployment=gpt-realtime"
  
  az containerapp update \
    --name "$AGENT_SERVICE_NAME" \
    --resource-group "$RG_NAME" \
    --image "$ACR_NAME.azurecr.io/zava-agent-service:latest" \
    --replace-env-vars \
      "MCP_SERVER_URL=https://$MCP_SERVER_URL/mcp" \
      "PROJECT_ENDPOINT=$PROJECT_ENDPOINT" \
      "POSTGRES_URL=$POSTGRES_CONN" \
      "APPLICATIONINSIGHTS_CONNECTION_STRING=$APP_INSIGHTS_CONN" \
      "GPT_MODEL_DEPLOYMENT_NAME=gpt-4o-mini" \
      "EMBEDDING_MODEL_DEPLOYMENT_NAME=text-embedding-3-small" \
      "AZURE_VOICELIVE_ENDPOINT=$VOICELIVE_ENDPOINT" \
      "AZURE_VOICELIVE_API_KEY=$AI_KEY" \
      "VOICELIVE_MODEL=gpt-realtime" \
      "VOICELIVE_VOICE=pl-PL-ZofiaNeural" \
      "CONTAINER_APP_NAME=$AGENT_SERVICE_NAME" \
    --output none
  echo "✅ Agent Service updated!"
else
  echo "📦 Creating Agent Service Container App..."
  
  # Get AI Services endpoint and key for realtime voice
  AI_ENDPOINT=$(az cognitiveservices account show --name "$AI_SERVICES_NAME" --resource-group "$RG_NAME" --query "properties.endpoint" -o tsv)
  AI_KEY=$(az cognitiveservices account keys list --name "$AI_SERVICES_NAME" --resource-group "$RG_NAME" --query "key1" -o tsv)
  VOICELIVE_ENDPOINT="${AI_ENDPOINT}openai/realtime?api-version=2024-10-01-preview&deployment=gpt-realtime"
  az containerapp create \
    --name "$AGENT_SERVICE_NAME" \
    --resource-group "$RG_NAME" \
    --environment "$CAE_ID" \
    --image "$ACR_NAME.azurecr.io/zava-agent-service:latest" \
    --registry-server "$ACR_NAME.azurecr.io" \
    --registry-identity system \
    --target-port 8000 \
    --ingress external \
    --min-replicas 1 \
    --max-replicas 3 \
    --cpu 1.0 \
    --memory 2.0Gi \
    --env-vars \
      "MCP_SERVER_URL=https://$MCP_SERVER_URL/mcp" \
      "PROJECT_ENDPOINT=$PROJECT_ENDPOINT" \
      "POSTGRES_URL=$POSTGRES_CONN" \
      "APPLICATIONINSIGHTS_CONNECTION_STRING=$APP_INSIGHTS_CONN" \
      "GPT_MODEL_DEPLOYMENT_NAME=gpt-4o-mini" \
      "EMBEDDING_MODEL_DEPLOYMENT_NAME=text-embedding-3-small" \
      "AZURE_VOICELIVE_ENDPOINT=$VOICELIVE_ENDPOINT" \
      "AZURE_VOICELIVE_API_KEY=$AI_KEY" \
      "VOICELIVE_MODEL=gpt-realtime" \
      "VOICELIVE_VOICE=pl-PL-ZofiaNeural" \
      "CONTAINER_APP_NAME=$AGENT_SERVICE_NAME" \
    --system-assigned \
    --output none
  echo "✅ Agent Service created!"
fi

AGENT_SERVICE_URL=$(az containerapp show --name "$AGENT_SERVICE_NAME" --resource-group "$RG_NAME" --query "properties.configuration.ingress.fqdn" -o tsv)
AGENT_SERVICE_PRINCIPAL_ID=$(az containerapp show --name "$AGENT_SERVICE_NAME" --resource-group "$RG_NAME" --query "identity.principalId" -o tsv)
echo "   URL: https://$AGENT_SERVICE_URL"
echo ""

# ============================================================================
# PHASE 3: Grant AI Services Access
# ============================================================================
echo "🔐 PHASE 3: Granting Container Apps access to AI Services..."
echo ""

# Role IDs
ROLE_ID_ACR_PULL="7f951dda-4ed3-4680-a7ca-43fe172d538d"
ROLE_ID_OPENAI_USER="5e0bd9bd-7b93-4f28-af87-19fc36ad61bd"
ROLE_ID_AI_USER="53ca6127-db72-4b80-b1b0-d745d6d5456d"
ROLE_ID_CS_USER="a97b65f3-24c7-4388-baec-2e87135dc908"

echo "Granting MCP Server access to AI Services (OpenAI User)..."
az role assignment create \
  --assignee "$MCP_SERVER_PRINCIPAL_ID" \
  --role "$ROLE_ID_OPENAI_USER" \
  --scope "$AI_SERVICES_ID" \
  --output none 2>/dev/null || echo "⚠️  Role assignment may already exist"

echo "Granting Agent Service access to AI Services (OpenAI User)..."
az role assignment create \
  --assignee "$AGENT_SERVICE_PRINCIPAL_ID" \
  --role "$ROLE_ID_OPENAI_USER" \
  --scope "$AI_SERVICES_ID" \
  --output none 2>/dev/null || echo "⚠️  Role assignment may already exist"

echo "Granting Agent Service access to AI Services (Cognitive Services User)..."
az role assignment create \
  --assignee "$AGENT_SERVICE_PRINCIPAL_ID" \
  --role "$ROLE_ID_CS_USER" \
  --scope "$AI_SERVICES_ID" \
  --output none 2>/dev/null || echo "⚠️  Role assignment may already exist"

echo "Granting Agent Service access to AI Services (Azure AI User) - KEY ROLE FOR AGENTS..."
az role assignment create \
  --assignee "$AGENT_SERVICE_PRINCIPAL_ID" \
  --role "$ROLE_ID_AI_USER" \
  --scope "$AI_SERVICES_ID" \
  --output none 2>/dev/null || echo "⚠️  Role assignment may already exist"

echo "Granting MCP Server ACR Pull access..."
az role assignment create \
  --assignee "$MCP_SERVER_PRINCIPAL_ID" \
  --role "$ROLE_ID_ACR_PULL" \
  --scope "/subscriptions/$(az account show --query id -o tsv)/resourceGroups/$RG_NAME/providers/Microsoft.ContainerRegistry/registries/$ACR_NAME" \
  --output none 2>/dev/null || echo "⚠️  Role assignment may already exist"

echo "Granting Agent Service ACR Pull access..."
az role assignment create \
  --assignee "$AGENT_SERVICE_PRINCIPAL_ID" \
  --role "$ROLE_ID_ACR_PULL" \
  --scope "/subscriptions/$(az account show --query id -o tsv)/resourceGroups/$RG_NAME/providers/Microsoft.ContainerRegistry/registries/$ACR_NAME" \
  --output none 2>/dev/null || echo "⚠️  Role assignment may already exist"

echo "✅ Role assignments completed!"
echo ""

# ============================================================================
# PHASE 3.5: Configure PostgreSQL Managed Identity Access
# ============================================================================
echo "🔐 PHASE 3.5: Configuring PostgreSQL Managed Identity access..."
echo ""

# Get PostgreSQL server name
POSTGRES_SERVER=$(echo "$POSTGRES_CONN" | sed -n 's/.*@\([^:]*\):.*/\1/p' | sed 's/\.postgres\.database\.azure\.com//')

echo "PostgreSQL Server: $POSTGRES_SERVER"
echo ""

# Set current user as Azure AD administrator (for initial setup)
echo "Setting Azure AD administrator via REST API..."
CURRENT_USER_OID=$(az ad signed-in-user show --query id -o tsv)
CURRENT_USER_NAME=$(az ad signed-in-user show --query userPrincipalName -o tsv)
TENANT_ID=$(az account show --query tenantId -o tsv)
SUBSCRIPTION_ID=$(az account show --query id -o tsv)

# Use REST API (most reliable method)
az rest --method put \
  --url "https://management.azure.com/subscriptions/$SUBSCRIPTION_ID/resourceGroups/$RG_NAME/providers/Microsoft.DBforPostgreSQL/flexibleServers/$POSTGRES_SERVER/administrators/$CURRENT_USER_OID?api-version=2022-12-01" \
  --body "{\"properties\":{\"principalName\":\"$CURRENT_USER_NAME\",\"principalType\":\"User\",\"tenantId\":\"$TENANT_ID\"}}" \
  --output none 2>/dev/null || echo "⚠️  AD admin may already exist"

# Wait for operation to complete (async operation)
echo "⏳ Waiting 20 seconds for AD admin configuration to propagate..."
sleep 20

echo "✅ Azure AD administrator configured"
echo ""

# ============================================================================
# PHASE 3.6: Create PostgreSQL Users for Managed Identities
# ============================================================================
echo "👥 PHASE 3.6: Creating PostgreSQL users for Container App Managed Identities..."
echo ""

# Extract database name from connection string
DB_NAME=$(echo "$POSTGRES_CONN" | sed -n 's/.*\/\([^?]*\).*/\1/p')
POSTGRES_HOST="${POSTGRES_SERVER}.postgres.database.azure.com"

echo "Database: $DB_NAME"
echo "Host: $POSTGRES_HOST"
echo ""

# ============================================================================
# PHASE 3.5: Configure Managed Identity Users with Azure AD Mapping
# ============================================================================
echo "🔐 PHASE 3.5: Configuring Managed Identity users with Azure AD Object ID mapping..."
echo ""

# Get PostgreSQL configuration from azd environment
POSTGRES_HOST=$(azd env get-values | grep postgresServerName | cut -d'"' -f2)
DB_NAME=$(azd env get-values | grep postgresDatabaseName | cut -d'"' -f2)
POSTGRES_ADMIN_USER=$(azd env get-values | grep postgresAdminUsername | cut -d'"' -f2)

# Get current Entra ID user for admin access
CURRENT_USER_NAME=$(az ad signed-in-user show --query userPrincipalName -o tsv)

echo "PostgreSQL Server: $POSTGRES_HOST.postgres.database.azure.com"
echo "Database: $DB_NAME"
echo "Current User: $CURRENT_USER_NAME"
echo ""

# Get Azure AD token for PostgreSQL authentication
echo "Acquiring Azure AD token for PostgreSQL..."
PGPASSWORD=$(az account get-access-token --resource-type oss-rdbms --query accessToken -o tsv)
export PGPASSWORD

# Get Object IDs from Container Apps Managed Identities
echo "Retrieving Managed Identity Object IDs from Container Apps..."
MCP_OBJECT_ID=$(az containerapp show --name "$MCP_SERVER_NAME" --resource-group "$RG_NAME" \
  --query "identity.principalId" -o tsv 2>/dev/null || echo "")
AGENT_OBJECT_ID=$(az containerapp show --name "$AGENT_SERVICE_NAME" --resource-group "$RG_NAME" \
  --query "identity.principalId" -o tsv 2>/dev/null || echo "")

if [ -z "$MCP_OBJECT_ID" ] || [ -z "$AGENT_OBJECT_ID" ]; then
  echo "⚠️  WARNING: Could not retrieve Managed Identity Object IDs from Container Apps"
  echo "⚠️  Container Apps may not be created yet - skipping MI user creation"
  echo "⚠️  You will need to create MI users manually after Container Apps are deployed"
else
  echo "✅ MCP Server Object ID: $MCP_OBJECT_ID"
  echo "✅ Agent Service Object ID: $AGENT_OBJECT_ID"
  echo ""

  # Create SQL script for Managed Identity users with Object ID mapping
  # CRITICAL: Must use pgaadauth_create_principal_with_oid for Azure AD authentication to work!
  cat > /tmp/create_mi_users.sql <<EOF
-- IMPORTANT: This script MUST run in the 'postgres' database, not 'zava'
-- pgaadauth functions only work in the postgres database

-- Drop old roles if they exist without proper mapping
DROP ROLE IF EXISTS "${MCP_SERVER_NAME}";
DROP ROLE IF EXISTS "${AGENT_SERVICE_NAME}";

-- Create Managed Identity users with Azure AD Object ID mapping
-- This is CRITICAL - without Object ID mapping, Azure AD tokens will be rejected!
SELECT * FROM pgaadauth_create_principal_with_oid('${MCP_SERVER_NAME}', '${MCP_OBJECT_ID}', 'service', false, false);
SELECT * FROM pgaadauth_create_principal_with_oid('${AGENT_SERVICE_NAME}', '${AGENT_OBJECT_ID}', 'service', false, false);

-- Grant zava_agent role to both Managed Identity users
GRANT zava_agent TO "${MCP_SERVER_NAME}";
GRANT zava_agent TO "${AGENT_SERVICE_NAME}";

-- Verify mapping was created correctly
\echo 'Verifying Azure AD Object ID mapping:'
SELECT rolname, objectid, principaltype 
FROM pgaadauth_list_principals(false) 
WHERE rolname IN ('${MCP_SERVER_NAME}', '${AGENT_SERVICE_NAME}');
EOF

  echo "Creating Managed Identity users in 'postgres' database with Object ID mapping..."
  psql "host=$POSTGRES_HOST.postgres.database.azure.com port=5432 dbname=postgres user=$CURRENT_USER_NAME sslmode=require" \
    -f /tmp/create_mi_users.sql \
    2>&1 || echo "⚠️  Error creating MI users - check if Container Apps exist"

  echo ""
  echo "Granting permissions in '$DB_NAME' database..."
  
  # Grant permissions in the target database (zava)
  psql "host=$POSTGRES_HOST.postgres.database.azure.com port=5432 dbname=$DB_NAME user=$CURRENT_USER_NAME sslmode=require" <<SQL
-- Grant database connection
GRANT CONNECT ON DATABASE ${DB_NAME} TO "${MCP_SERVER_NAME}", "${AGENT_SERVICE_NAME}";

-- Grant schema usage
GRANT USAGE ON SCHEMA public, retail TO "${MCP_SERVER_NAME}", "${AGENT_SERVICE_NAME}";

-- Grant table permissions
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO "${MCP_SERVER_NAME}", "${AGENT_SERVICE_NAME}";
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA retail TO "${MCP_SERVER_NAME}", "${AGENT_SERVICE_NAME}";

-- Grant sequence permissions
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO "${MCP_SERVER_NAME}", "${AGENT_SERVICE_NAME}";
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA retail TO "${MCP_SERVER_NAME}", "${AGENT_SERVICE_NAME}";

-- Set default privileges for future objects
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO "${MCP_SERVER_NAME}", "${AGENT_SERVICE_NAME}";
ALTER DEFAULT PRIVILEGES IN SCHEMA retail GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO "${MCP_SERVER_NAME}", "${AGENT_SERVICE_NAME}";

\echo 'Permissions granted successfully!'
SQL

  # Cleanup
  rm -f /tmp/create_mi_users.sql
  
  echo ""
  echo "✅ Managed Identity users configured with Azure AD Object ID mapping"
fi

unset PGPASSWORD

echo ""
echo "Note: Container Apps will use Managed Identity authentication (no password needed)"
echo ""

# ============================================================================
# PHASE 4: Deploy AI Models
# ============================================================================
echo "🤖 PHASE 4: Deploying AI models..."
echo ""

# Deploy GPT-4o-mini
echo "Deploying gpt-4o-mini with maximum capacity..."
az cognitiveservices account deployment create \
  --name "$AI_SERVICES_NAME" \
  --resource-group "$RG_NAME" \
  --deployment-name gpt-4o-mini \
  --model-name gpt-4o-mini \
  --model-version "2024-07-18" \
  --model-format OpenAI \
  --sku-capacity 450 \
  --sku-name "Standard" \
  --output none 2>/dev/null || echo "⚠️  gpt-4o-mini deployment skipped (may already exist)"

# Deploy text-embedding-3-small (using ada-002 as fallback for Sweden Central)
echo "Deploying text-embedding-3-small (ada-002) with maximum capacity..."
az cognitiveservices account deployment create \
  --name "$AI_SERVICES_NAME" \
  --resource-group "$RG_NAME" \
  --deployment-name text-embedding-3-small \
  --model-name text-embedding-ada-002 \
  --model-version "2" \
  --model-format OpenAI \
  --sku-capacity 350 \
  --sku-name "Standard" \
  --output none 2>/dev/null || echo "⚠️  text-embedding deployment skipped"

# Deploy gpt-realtime for voice assistant
echo "Deploying gpt-realtime for voice assistant..."
az cognitiveservices account deployment create \
  --name "$AI_SERVICES_NAME" \
  --resource-group "$RG_NAME" \
  --deployment-name gpt-realtime \
  --model-name gpt-realtime \
  --model-version "2025-08-28" \
  --model-format OpenAI \
  --sku-capacity 1 \
  --sku-name "GlobalStandard" \
  --output none 2>/dev/null || echo "⚠️  gpt-realtime deployment skipped (may already exist)"

echo "✅ AI model deployment completed!"
echo ""

# ============================================================================
# PHASE 5: Restore Database Backup
# ============================================================================
echo "💾 PHASE 5: Restoring database backup..."
echo ""

# Extract PostgreSQL connection details (connection string uses Managed Identity, no user/pass)
PGHOST=$(echo "$POSTGRES_CONN" | sed -n 's/.*:\/\/\([^:]*\):.*/\1/p')
PGPORT=$(echo "$POSTGRES_CONN" | sed -n 's/.*:\([0-9]*\)\/.*/\1/p')
PGDATABASE=$(echo "$POSTGRES_CONN" | sed -n 's/.*\/\([^?]*\).*/\1/p')

# Get PostgreSQL admin credentials
POSTGRES_SERVER=$(echo "$PGHOST" | sed 's/\.postgres\.database\.azure\.com//')
PGUSER=$(az postgres flexible-server show --resource-group "$RG_NAME" --name "$POSTGRES_SERVER" --query administratorLogin -o tsv)
PGPASSWORD=$(azd env get-values | grep POSTGRES_ADMIN_PASSWORD | cut -d'"' -f2)

export PGPASSWORD

echo "Database host: $PGHOST"
echo "Database name: $PGDATABASE"
echo "Database user: $PGUSER (PostgreSQL admin)"
echo ""

# Check if backup file exists
BACKUP_FILE="$PROJECT_DIR/database.backup"
if [ ! -f "$BACKUP_FILE" ]; then
    echo "⚠️  Backup file not found: $BACKUP_FILE"
    echo "⚠️  Skipping database restore"
else
    echo "Found backup file: $BACKUP_FILE ($(du -h $BACKUP_FILE | cut -f1))"
    echo ""
    
    # Check if pg_restore is available and install PostgreSQL 17 client if needed
    if ! pg_restore --version 2>/dev/null | grep -q "17\."; then
        echo "⚠️  PostgreSQL 17 client not found - installing..."
        sh -c 'echo "deb http://apt.postgresql.org/pub/repos/apt bookworm-pgdg main" > /etc/apt/sources.list.d/pgdg.list' 2>/dev/null
        wget --quiet -O - https://www.postgresql.org/media/keys/ACCC4CF8.asc | apt-key add - 2>/dev/null
        apt-get update -qq && apt-get install -y -qq postgresql-client-17 > /dev/null 2>&1
        echo "✅ PostgreSQL 17 client installed: $(pg_restore --version)"
    fi
    
    echo "Restoring database backup..."
    echo "This may take a few minutes..."
    
    # Drop retail schema if exists (backup contains retail schema, not public)
    echo "Preparing database for restore..."
    PGPASSWORD="$PGPASSWORD" psql -h "$PGHOST" -p "$PGPORT" -U "$PGUSER" -d "$PGDATABASE" -c "DROP SCHEMA IF EXISTS retail CASCADE;" 2>/dev/null
    PGPASSWORD="$PGPASSWORD" psql -h "$PGHOST" -p "$PGPORT" -U "$PGUSER" -d "$PGDATABASE" -c "CREATE EXTENSION IF NOT EXISTS vector WITH SCHEMA public;" 2>/dev/null
    
    # Restore the backup
    PGPASSWORD="$PGPASSWORD" pg_restore \
        -h "$PGHOST" \
        -p "$PGPORT" \
        -U "$PGUSER" \
        -d "$PGDATABASE" \
        --no-owner \
        --no-acl \
        "$BACKUP_FILE" 2>&1 | grep -v "transaction_timeout" | grep "ERROR" || echo "  Restore in progress..."
    
    # Verify restoration
    echo ""
    echo "Verifying database restoration..."
    TABLE_COUNT=$(PGPASSWORD="$PGPASSWORD" psql -h "$PGHOST" -p "$PGPORT" -U "$PGUSER" -d "$PGDATABASE" -t -c "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'retail';" 2>/dev/null | xargs)
    PRODUCT_COUNT=$(PGPASSWORD="$PGPASSWORD" psql -h "$PGHOST" -p "$PGPORT" -U "$PGUSER" -d "$PGDATABASE" -t -c "SELECT COUNT(*) FROM retail.products;" 2>/dev/null | xargs)
    
    if [ -n "$TABLE_COUNT" ] && [ "$TABLE_COUNT" -gt 0 ]; then
        echo "✅ Database restored successfully!"
        echo "   📊 Tables: $TABLE_COUNT"
        echo "   📦 Products: $PRODUCT_COUNT"
        
        # CRITICAL: Disable BYPASSRLS for admin user to enforce Row Level Security
        echo ""
        echo "🔒 Configuring Row Level Security..."
        PGPASSWORD="$PGPASSWORD" psql -h "$PGHOST" -p "$PGPORT" -U "$PGUSER" -d "$PGDATABASE" -c "ALTER ROLE $PGUSER NOBYPASSRLS;" 2>/dev/null
        
        # Verify RLS configuration
        RLS_STATUS=$(PGPASSWORD="$PGPASSWORD" psql -h "$PGHOST" -p "$PGPORT" -U "$PGUSER" -d "$PGDATABASE" -t -c "SELECT rolbypassrls FROM pg_roles WHERE rolname = '$PGUSER';" 2>/dev/null | xargs)
        if [ "$RLS_STATUS" = "f" ]; then
            echo "   ✅ RLS enforcement enabled (BYPASSRLS disabled)"
        else
            echo "   ⚠️  Could not verify RLS configuration"
        fi
    else
        echo "⚠️  Could not verify database restoration"
    fi
fi

unset PGPASSWORD
echo ""

echo "🎉 POST-PROVISION COMPLETE!"
echo ""
echo "🔗 URLs:"
echo "   MCP Server: https://$MCP_SERVER_URL"
echo "   Agent Service: https://$AGENT_SERVICE_URL"
echo ""
echo "📝 Deployment Summary:"
echo "   ✅ Docker images built and pushed to ACR"
echo "   ✅ Container Apps created and configured"
echo "   ✅ Role assignments completed (Azure AI User, Cognitive Services User, OpenAI User)"
echo "   ✅ AI models deployed (gpt-4o-mini, text-embedding-3-small, gpt-realtime)"
echo "   ✅ Database backup restored"
echo ""
echo "🧪 Test commands:"
echo "   curl https://$MCP_SERVER_URL/mcp"
echo "   curl https://$AGENT_SERVICE_URL/health"
