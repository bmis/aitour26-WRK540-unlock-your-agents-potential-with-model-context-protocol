# Automated Docker Build & Push

## Overview

The Zava Agent deployment now includes **automated Docker image building and pushing** as part of the `azd` workflow.

## How It Works

### Automatic Process (Recommended)

When you run `azd up` or `azd provision`, the system automatically:

1. **Pre-provision Hook** (optional):
   - Checks if ACR already exists
   - If yes, builds and pushes images before infrastructure deployment
   - If no, skips to provision (ACR will be created)

2. **Provision**:
   - Creates all Azure infrastructure (ACR, Container Apps, PostgreSQL, AI Foundry, etc.)

3. **Post-provision Hook** (always runs):
   - Detects the ACR name from deployed resources
   - Checks which Docker images are missing
   - Builds and pushes only the missing images to ACR
   - Container Apps automatically pull the images

### Commands

```bash
# Full deployment with automatic Docker builds
azd up

# Or provision infrastructure (includes Docker builds)
azd provision

# Manual Docker build/push (if needed)
./build-and-push-images.sh
```

## Hooks

### Pre-provision Hook (`hooks/preprovision.sh`)
- Runs BEFORE infrastructure creation
- Only builds images if ACR already exists
- Continues even if it fails (non-blocking)

### Post-provision Hook (`hooks/postprovision.sh`)
- Runs AFTER infrastructure creation
- Always ensures images are in ACR
- Builds only missing images (efficient)
- Fails the deployment if images can't be pushed

## What Gets Built

1. **MCP Server** (`zava-mcp-server:latest`)
   - Source: `mcp-server/`
   - Dockerfile: `mcp-server/Dockerfile`
   - Port: 8001

2. **Agent Service** (`zava-agent-service:latest`)
   - Source: `agent-service/`
   - Dockerfile: `agent-service/Dockerfile`
   - Port: 8006

## Troubleshooting

### Images Not Found During Deployment

If Container Apps fail with "manifest not found":
1. Infrastructure created but images not pushed yet
2. Run: `./build-and-push-images.sh` manually
3. Then: `azd provision` again to update Container Apps

### Build Failures

Check:
- Docker daemon is running: `docker ps`
- Azure CLI logged in: `az account show`
- ACR access: `az acr login --name <acr-name>`

### Hook Not Running

Ensure:
- Hooks have execute permissions: `chmod +x hooks/*.sh`
- You're in the project root directory
- `azure.yaml` references the hooks correctly

## Manual Build (Alternative)

If you prefer manual control:

```bash
# 1. Get ACR name
ACR_NAME=$(az acr list --query "[?starts_with(name, 'acrzavatest')].name | [0]" -o tsv)

# 2. Login to ACR
az acr login --name $ACR_NAME

# 3. Build and push MCP Server
cd mcp-server
docker build -t $ACR_NAME.azurecr.io/zava-mcp-server:latest .
docker push $ACR_NAME.azurecr.io/zava-mcp-server:latest

# 4. Build and push Agent Service
cd ../agent-service
docker build -t $ACR_NAME.azurecr.io/zava-agent-service:latest .
docker push $ACR_NAME.azurecr.io/zava-agent-service:latest
```

## Benefits

✅ **Fully Automated**: No manual Docker commands needed  
✅ **Efficient**: Only builds/pushes missing images  
✅ **Reliable**: Ensures images exist before Container Apps start  
✅ **Flexible**: Can still build manually if needed  
✅ **Cross-platform**: Works on Linux, macOS, and Windows (PowerShell)

## Files

- `hooks/preprovision.sh` - Pre-provision hook (Linux/macOS)
- `hooks/postprovision.sh` - Post-provision hook (Linux/macOS)
- `build-and-push-images.sh` - Standalone build script
- `azure.yaml` - Hook configuration
