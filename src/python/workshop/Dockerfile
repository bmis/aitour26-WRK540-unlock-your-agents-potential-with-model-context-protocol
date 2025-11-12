# Dockerfile for Azure AI Agent Service (Workshop App)
# Build this from the workspace root: docker build -f src/python/workshop/Dockerfile .
FROM python:3.13-slim-bookworm

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    libpq-dev \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements from workspace root
COPY requirements.lock.txt requirements.txt

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Create directory structure
RUN mkdir -p /app/workshop /app/mcp_server /app/shared /app/shared/files

# Copy workshop application files
COPY src/python/workshop/*.py /app/workshop/
COPY src/python/workshop/.env.example /app/workshop/.env.example
COPY src/python/workshop/startup_container.sh /app/workshop/startup_container.sh
COPY src/python/workshop/static/ /app/workshop/static/
RUN chmod +x /app/workshop/startup_container.sh

# Copy shared files (instructions, scripts)
COPY src/shared/instructions/ /app/shared/instructions/
COPY src/shared/scripts/ /app/shared/scripts/

# Copy MCP server
COPY src/python/mcp_server/ /app/mcp_server/

# Set Python path to include all necessary directories
ENV PYTHONPATH=/app:/app/workshop:/app/mcp_server:/app/shared
ENV PYTHONUNBUFFERED=1
ENV PORT=8000

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Set working directory to workshop
WORKDIR /app/workshop

# Run the startup script (starts MCP server + main app)
CMD ["/app/workshop/startup_container.sh"]
