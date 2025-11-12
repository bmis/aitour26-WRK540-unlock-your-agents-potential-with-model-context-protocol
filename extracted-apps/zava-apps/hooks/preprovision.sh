#!/bin/bash
set -e

# Get script directory for relative paths
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

echo ""
echo "═══════════════════════════════════════════════════════════"
echo "  Azure Location Configuration"
echo "═══════════════════════════════════════════════════════════"
echo ""

# Ensure AZURE_LOCATION is set (required for subscription-level Bicep deployment)
if ! azd env get-values | grep -q "AZURE_LOCATION"; then
    # Get location from azd (user will be prompted if not set)
    echo "⚠️  AZURE_LOCATION not set. It will be requested during deployment."
    echo "ℹ️  For future runs, this value will be saved."
else
    CURRENT_LOCATION=$(azd env get-values | grep "AZURE_LOCATION" | cut -d'=' -f2 | tr -d '"')
    echo "✅ Using Azure location: $CURRENT_LOCATION"
fi

echo ""
echo "═══════════════════════════════════════════════════════════"
echo "  PostgreSQL Configuration"
echo "═══════════════════════════════════════════════════════════"
echo ""

# Check if password is already set
if azd env get-values | grep -q "POSTGRES_ADMIN_PASSWORD"; then
    echo "✅ PostgreSQL admin password already configured"
else
    echo "🔐 Generating secure PostgreSQL administrator password..."
    
    # Generate a secure random password (16 characters: uppercase, lowercase, numbers, special chars)
    POSTGRES_PWD=$(openssl rand -base64 12 | tr -d "=+/" | cut -c1-12)
    # Add complexity: uppercase, number, special char
    POSTGRES_PWD="Pg${POSTGRES_PWD}#9"
    
    # Store password as environment variable AND Bicep parameter
    # AZD automatically maps POSTGRES_ADMIN_PASSWORD to postgresAdminPassword parameter
    azd env set POSTGRES_ADMIN_PASSWORD "$POSTGRES_PWD"
    
    echo "✅ Password generated and saved securely"
    echo "ℹ️  Password format: Pg[random12chars]#9"
    echo ""
    echo "⚠️  IMPORTANT: This password is only used for PostgreSQL server creation."
    echo "   The application uses Azure Managed Identity for authentication (no password)."
    
    # Clear variable
    unset POSTGRES_PWD
fi

echo ""
echo "═══════════════════════════════════════════════════════════"
echo ""

echo "🔍 Pre-provision: Building and pushing Docker images..."

# Get ACR name - try from existing resources first, otherwise will be created during provision
ACR_NAME=$(az acr list --query "[?starts_with(name, 'acrzavatest')].name | [0]" -o tsv 2>/dev/null || echo "")

if [ -z "$ACR_NAME" ]; then
    echo "⏭️  ACR not found yet - will be created during provision"
    echo "ℹ️  Docker images will need to be pushed after infrastructure is created"
    exit 0
fi

echo "✅ Found ACR: $ACR_NAME"

# Login to ACR
echo "🔐 Logging in to ACR..."
az acr login --name $ACR_NAME

# Build and push MCP Server
echo "🐳 Building MCP Server image..."
cd "$PROJECT_DIR/mcp-server"
docker build -t $ACR_NAME.azurecr.io/zava-mcp-server:latest .
echo "📤 Pushing MCP Server image..."
docker push $ACR_NAME.azurecr.io/zava-mcp-server:latest
echo "✅ MCP Server image pushed"

# Build and push Agent Service
echo "🐳 Building Agent Service image..."
cd "$PROJECT_DIR/agent-service"
docker build -t $ACR_NAME.azurecr.io/zava-agent-service:latest .
echo "📤 Pushing Agent Service image..."
docker push $ACR_NAME.azurecr.io/zava-agent-service:latest
echo "✅ Agent Service image pushed"

cd "$PROJECT_DIR"
echo "🎉 All Docker images built and pushed successfully!"
