#!/bin/bash
# Configure additional environment variables for Azure Web App
# Run this after initial deployment to add PostgreSQL and other settings

set -e

RESOURCE_GROUP="rg-zava-agent-wks-28102025"
APP_NAME="webapp-zava-agent-wks-28102025"

# PostgreSQL Configuration - EDIT THESE VALUES
POSTGRES_HOST="<your-postgres-server>.postgres.database.azure.com"
POSTGRES_USER="<username>"
POSTGRES_PASSWORD="<password>"
POSTGRES_DB="zava"
POSTGRES_PORT="5432"

# Construct PostgreSQL URL
POSTGRES_URL="postgresql://${POSTGRES_USER}:${POSTGRES_PASSWORD}@${POSTGRES_HOST}:${POSTGRES_PORT}/${POSTGRES_DB}"

echo "Configuring additional settings for $APP_NAME..."

# Add PostgreSQL configuration
az webapp config appsettings set \
    --name "$APP_NAME" \
    --resource-group "$RESOURCE_GROUP" \
    --settings \
        POSTGRES_URL="$POSTGRES_URL" \
        POSTGRES_HOST="$POSTGRES_HOST" \
        POSTGRES_USER="$POSTGRES_USER" \
        POSTGRES_PASSWORD="$POSTGRES_PASSWORD" \
        POSTGRES_DB="$POSTGRES_DB" \
        POSTGRES_PORT="$POSTGRES_PORT"

echo "✓ PostgreSQL configuration added"

# Optional: Configure CORS if needed
# az webapp cors add \
#     --name "$APP_NAME" \
#     --resource-group "$RESOURCE_GROUP" \
#     --allowed-origins "*"

# Optional: Enable detailed logging
az webapp log config \
    --name "$APP_NAME" \
    --resource-group "$RESOURCE_GROUP" \
    --docker-container-logging filesystem \
    --level information

echo "✓ Logging configured"

# Restart to apply changes
az webapp restart \
    --name "$APP_NAME" \
    --resource-group "$RESOURCE_GROUP"

echo "✓ Configuration complete!"
