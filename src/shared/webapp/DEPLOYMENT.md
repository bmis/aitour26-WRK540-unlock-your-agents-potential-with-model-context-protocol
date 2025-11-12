# Wdrożenie Aplikacji do Azure App Service

Ten folder zawiera aplikację webową do interakcji z agentem AI oraz skrypty do wdrożenia na Azure App Service jako kontener Docker.

## 📋 Zawartość

- `app.py` - Główna aplikacja FastAPI
- `otel.py` - Konfiguracja OpenTelemetry dla monitoringu
- `static/` - Pliki statyczne (HTML, CSS, JS, ikony)
- `Dockerfile` - Definicja obrazu Docker
- `.dockerignore` - Pliki wykluczane z obrazu Docker
- `requirements.txt` - Zależności Python
- `startup.sh` - Skrypt startowy dla Azure App Service
- `deploy_to_azure.sh` - Automatyczny skrypt wdrożenia

## 🚀 Szybkie Wdrożenie

### Wymagania wstępne

1. **Azure CLI** - zainstalowane i zalogowane
   ```bash
   az login
   az account set --subscription <your-subscription-id>
   ```

2. **Docker** - zainstalowany i uruchomiony
   ```bash
   docker --version
   ```

3. **Uprawnienia Azure** - dostęp do zasobów w grupie zasobów

### Automatyczne Wdrożenie

Uruchom skrypt wdrożeniowy:

```bash
cd src/shared/webapp
chmod +x deploy_to_azure.sh
./deploy_to_azure.sh
```

Skrypt automatycznie:
1. ✅ Tworzy Azure Container Registry (ACR)
2. ✅ Buduje obraz Docker
3. ✅ Wysyła obraz do ACR
4. ✅ Tworzy App Service Plan (Linux, B1)
5. ✅ Tworzy/aktualizuje Web App
6. ✅ Konfiguruje zmienne środowiskowe
7. ✅ Włącza ciągłe wdrażanie
8. ✅ Restartuje aplikację

## ⚙️ Konfiguracja

### Zmienne Środowiskowe

Aplikacja wymaga następujących zmiennych (konfigurowane przez skrypt):

```bash
# Azure AI Project
PROJECT_ENDPOINT="https://fdy-zava-agent-wks-28102025.services.ai.azure.com/api/projects/prj-zava-agent-wks-28102025"
GPT_MODEL_DEPLOYMENT_NAME="gpt-4o-mini"
EMBEDDING_MODEL_DEPLOYMENT_NAME="text-embedding-3-small"

# Application Insights
APPLICATIONINSIGHTS_CONNECTION_STRING="InstrumentationKey=...;IngestionEndpoint=...;LiveEndpoint=...;ApplicationId=..."

# PostgreSQL Database (wymagane dla serwera MCP)
POSTGRES_URL="postgresql://username:password@host:5432/database"

# Agent Service (jeśli działa osobno)
services__dotnet-agent-app__http__0="http://agent-service-url:8006"

# App Service
WEBSITES_PORT=8000
PORT=8000
SCM_DO_BUILD_DURING_DEPLOYMENT=true
```

### Edycja Konfiguracji

Przed wdrożeniem, zmodyfikuj następujące wartości w `deploy_to_azure.sh`:

```bash
# Nazwy zasobów
RESOURCE_GROUP="rg-zava-agent-wks-28102025"
APP_NAME="webapp-zava-agent-wks-28102025"
ACR_NAME="acrzavaagent28102025"  # Musi być globalnie unikalna

# Lokalizacja
LOCATION="polandcentral"

# Zmienne środowiskowe aplikacji
PROJECT_ENDPOINT="..."
APPLICATIONINSIGHTS_CONNECTION_STRING="..."
```

## 🔧 Ręczne Wdrożenie

### Krok 1: Zbuduj Obraz Docker

```bash
cd src/shared/webapp
docker build -t zava-web-app:latest .
```

### Krok 2: Przetestuj Lokalnie

```bash
# Ustaw zmienne środowiskowe
export PROJECT_ENDPOINT="https://..."
export POSTGRES_URL="postgresql://..."
export APPLICATIONINSIGHTS_CONNECTION_STRING="..."

# Uruchom kontener
docker run -p 8000:8000 \
  -e PROJECT_ENDPOINT \
  -e POSTGRES_URL \
  -e APPLICATIONINSIGHTS_CONNECTION_STRING \
  zava-web-app:latest

# Sprawdź w przeglądarce
open http://localhost:8000
```

### Krok 3: Wyślij do Azure Container Registry

```bash
# Zaloguj się do ACR
az acr login --name acrzavaagent28102025

# Tag obrazu
docker tag zava-web-app:latest acrzavaagent28102025.azurecr.io/zava-web-app:latest

# Wyślij obraz
docker push acrzavaagent28102025.azurecr.io/zava-web-app:latest
```

### Krok 4: Utwórz App Service

```bash
# Utwórz App Service Plan
az appservice plan create \
  --name webapp-zava-agent-wks-28102025-plan \
  --resource-group rg-zava-agent-wks-28102025 \
  --is-linux \
  --sku B1

# Utwórz Web App
az webapp create \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025 \
  --plan webapp-zava-agent-wks-28102025-plan \
  --deployment-container-image-name acrzavaagent28102025.azurecr.io/zava-web-app:latest

# Skonfiguruj ACR credentials
ACR_USERNAME=$(az acr credential show --name acrzavaagent28102025 --query username -o tsv)
ACR_PASSWORD=$(az acr credential show --name acrzavaagent28102025 --query "passwords[0].value" -o tsv)

az webapp config container set \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025 \
  --docker-custom-image-name acrzavaagent28102025.azurecr.io/zava-web-app:latest \
  --docker-registry-server-url https://acrzavaagent28102025.azurecr.io \
  --docker-registry-server-user $ACR_USERNAME \
  --docker-registry-server-password $ACR_PASSWORD
```

### Krok 5: Skonfiguruj Zmienne Środowiskowe

```bash
az webapp config appsettings set \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025 \
  --settings \
    PROJECT_ENDPOINT="https://fdy-zava-agent-wks-28102025.services.ai.azure.com/api/projects/prj-zava-agent-wks-28102025" \
    GPT_MODEL_DEPLOYMENT_NAME="gpt-4o-mini" \
    EMBEDDING_MODEL_DEPLOYMENT_NAME="text-embedding-3-small" \
    APPLICATIONINSIGHTS_CONNECTION_STRING="..." \
    POSTGRES_URL="postgresql://..." \
    WEBSITES_PORT=8000 \
    PORT=8000
```

## 📊 Monitorowanie i Diagnostyka

### Sprawdź Status

```bash
# Health check
curl https://webapp-zava-agent-wks-28102025.azurewebsites.net/health

# Przeglądaj logi w czasie rzeczywistym
az webapp log tail \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025

# Pobierz ostatnie logi
az webapp log download \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025 \
  --log-file logs.zip
```

### Application Insights

Aplikacja automatycznie wysyła telemetrię do Application Insights:
- Śledzenie żądań HTTP
- Metryki wydajności
- Logi aplikacji
- Wyjątki

Sprawdź w Azure Portal:
```
Resource Group > rg-zava-agent-wks-28102025 > Application Insights
```

### Debugging

```bash
# SSH do kontenera (jeśli włączone)
az webapp ssh \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025

# Sprawdź zmienne środowiskowe
az webapp config appsettings list \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025

# Restart aplikacji
az webapp restart \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025
```

## 🔄 Aktualizacja Aplikacji

Po dokonaniu zmian w kodzie:

```bash
# 1. Zbuduj nowy obraz
docker build -t zava-web-app:latest .

# 2. Zaloguj się do ACR
az acr login --name acrzavaagent28102025

# 3. Tag i push
docker tag zava-web-app:latest acrzavaagent28102025.azurecr.io/zava-web-app:latest
docker push acrzavaagent28102025.azurecr.io/zava-web-app:latest

# 4. Restart Web App (automatycznie pobierze nowy obraz)
az webapp restart \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025
```

Lub po prostu uruchom ponownie:
```bash
./deploy_to_azure.sh
```

## 🛡️ Bezpieczeństwo

### Managed Identity

Zalecane: użyj Managed Identity zamiast connection strings:

```bash
# Włącz system-assigned identity
az webapp identity assign \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025

# Przypisz role
IDENTITY_ID=$(az webapp identity show --name webapp-zava-agent-wks-28102025 --resource-group rg-zava-agent-wks-28102025 --query principalId -o tsv)

az role assignment create \
  --assignee $IDENTITY_ID \
  --role "Cognitive Services User" \
  --scope /subscriptions/<subscription-id>/resourceGroups/rg-zava-agent-wks-28102025
```

### PostgreSQL Firewall

Dodaj IP App Service do reguł firewall PostgreSQL:

```bash
# Pobierz outbound IPs
az webapp show \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025 \
  --query possibleOutboundIpAddresses -o tsv
```

## 🏗️ Architektura

```
┌─────────────────────────────────────────────────────────┐
│                    Azure App Service                     │
│  ┌───────────────────────────────────────────────────┐  │
│  │           Docker Container (Web App)              │  │
│  │  ┌──────────────────────────────────────────┐    │  │
│  │  │  FastAPI Application (app.py)             │    │  │
│  │  │  - Web Interface                          │    │  │
│  │  │  - File Upload                            │    │  │
│  │  │  - Chat Streaming                         │    │  │
│  │  └──────────────────────────────────────────┘    │  │
│  │                      ↓                            │  │
│  │  ┌──────────────────────────────────────────┐    │  │
│  │  │  MCP Server (sales_analysis)              │    │  │
│  │  │  - PostgreSQL Integration                 │    │  │
│  │  │  - Data Analysis Tools                    │    │  │
│  │  └──────────────────────────────────────────┘    │  │
│  └───────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
                      ↓            ↓
        ┌─────────────────────────────────────┐
        │   Azure AI Foundry (Project)        │
        │   - GPT-4o-mini                     │
        │   - Text Embeddings                 │
        └─────────────────────────────────────┘
                      ↓
        ┌─────────────────────────────────────┐
        │   Azure Database for PostgreSQL     │
        │   - Product Data                    │
        │   - Sales Analysis                  │
        │   - Row-Level Security              │
        └─────────────────────────────────────┘
                      ↓
        ┌─────────────────────────────────────┐
        │   Application Insights              │
        │   - Telemetry                       │
        │   - Logging                         │
        │   - Performance Metrics             │
        └─────────────────────────────────────┘
```

## 🐛 Rozwiązywanie Problemów

### Problem: Aplikacja nie startuje

**Rozwiązanie**: Sprawdź logi
```bash
az webapp log tail --name webapp-zava-agent-wks-28102025 --resource-group rg-zava-agent-wks-28102025
```

### Problem: Błędy połączenia z bazą danych

**Rozwiązanie**: 
1. Sprawdź `POSTGRES_URL` w konfiguracji
2. Zweryfikuj reguły firewall PostgreSQL
3. Sprawdź czy IP App Service jest dozwolone

### Problem: 503 Service Unavailable

**Rozwiązanie**:
1. Sprawdź czy kontener się uruchomił: `az webapp log tail ...`
2. Zweryfikuj health check: `curl https://...azurewebsites.net/health`
3. Zwiększ timeout startowy w App Service

### Problem: Powolne odpowiedzi

**Rozwiązanie**:
1. Rozważ upgrade planu App Service (z B1 na P1V2)
2. Sprawdź metryki w Application Insights
3. Zoptymalizuj zapytania do bazy danych

## 📚 Dodatkowe Zasoby

- [Azure App Service Documentation](https://docs.microsoft.com/azure/app-service/)
- [Docker Documentation](https://docs.docker.com/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Azure Container Registry](https://docs.microsoft.com/azure/container-registry/)

## 📞 Wsparcie

W przypadku problemów:
1. Sprawdź logi aplikacji
2. Przejrzyj dokumentację Azure
3. Skontaktuj się z zespołem DevOps

---

**Wersja**: 1.0.0  
**Data ostatniej aktualizacji**: Październik 2025
