#!/bin/bash
# Startup script for Azure App Service

set -e

echo "Starting Azure AI Agent Web Application..."
echo "Port: ${PORT:-8000}"
echo "Agent Service URL: ${AGENT_SERVICE_URL:-http://127.0.0.1:8006}"

# Run database migrations if needed (placeholder)
# python manage_db.py migrate

# Start the application using uvicorn
exec python -m uvicorn app:app --host 0.0.0.0 --port "${PORT:-8000}" --log-level info
