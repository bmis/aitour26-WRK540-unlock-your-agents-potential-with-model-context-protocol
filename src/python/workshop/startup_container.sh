#!/bin/bash
# Startup script for Azure App Service
# Starts MCP server in background, then starts the main app

set -e

echo "==================================="
echo "Starting Zava Agent Service"
echo "==================================="

# Set default ports
export PORT=${PORT:-8000}
export MCP_SERVER_PORT=${MCP_SERVER_PORT:-8001}

echo "Main app port: $PORT"
echo "MCP server port: $MCP_SERVER_PORT"

# Start MCP server in background
echo "Starting MCP server on port $MCP_SERVER_PORT..."
cd /app/mcp_server/sales_analysis
PORT="$MCP_SERVER_PORT" python sales_analysis.py &
MCP_PID=$!
echo "MCP server started with PID: $MCP_PID"

# Wait a bit for MCP server to initialize
sleep 3

# Check if MCP server is running
if ! kill -0 $MCP_PID 2>/dev/null; then
    echo "ERROR: MCP server failed to start"
    exit 1
fi

echo "MCP server is running"

# Start the main application
echo "Starting main application on port $PORT..."
cd /app/workshop
exec python -m uvicorn app:app --host 0.0.0.0 --port "$PORT"
