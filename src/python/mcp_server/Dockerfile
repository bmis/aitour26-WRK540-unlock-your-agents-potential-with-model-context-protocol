# Dockerfile for MCP Server
# Build this from the workspace root: docker build -f src/python/mcp_server/Dockerfile .
FROM python:3.13-slim-bookworm

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements from workspace root
COPY requirements.lock.txt requirements.txt

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Create directory structure
RUN mkdir -p /app/mcp_server

# Copy MCP server files
COPY src/python/mcp_server/ /app/mcp_server/

# Set Python path
ENV PYTHONPATH=/app:/app/mcp_server
ENV PYTHONUNBUFFERED=1
ENV PORT=8001

# Expose port
EXPOSE 8001

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:8001/mcp || exit 1

# Set working directory to mcp_server
WORKDIR /app/mcp_server/sales_analysis

# Run the MCP server
CMD ["python", "sales_analysis.py"]
