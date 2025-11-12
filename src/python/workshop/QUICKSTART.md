# 🚀 Quick Start - Wdrożenie Agent Service do Azure

⚠️ **WAŻNE**: To jest **Agent Service** (główna aplikacja), nie tylko frontend!

## Krok po kroku

### 1. Przejdź do katalogu aplikacji
```bash
cd /workspace/src/python/workshop
```

### 2. Zweryfikuj konfigurację
Otwórz plik `deploy_to_azure.sh` i sprawdź/zaktualizuj:
- `RESOURCE_GROUP` - grupa zasobów Azure
- `APP_NAME` - nazwa aplikacji
- `ACR_NAME` - nazwa rejestru kontenerów (musi być unikalna globalnie!)
- `LOCATION` - lokalizacja Azure
- **`POSTGRES_URL`** - ⚠️ **WYMAGANE!** Connection string do Azure PostgreSQL
  ```
  postgresql://username:password@server.postgres.database.azure.com:5432/zava
  ```
- Zmienne środowiskowe (PROJECT_ENDPOINT, etc.)

### 3. Zaloguj się do Azure
```bash
az login
az account set --subscription <your-subscription-id>
```

### 3a. Pobierz connection string do PostgreSQL (jeśli nie masz)

**Opcja 1: Użyj pomocniczego skryptu (najłatwiejsze)**
```bash
./find_postgres.sh
```
Ten skrypt automatycznie znajdzie serwer PostgreSQL i wyświetli gotowy connection string.

**Opcja 2: Ręcznie przez Azure CLI**
```bash
# Znajdź nazwę serwera PostgreSQL
az postgres flexible-server list --resource-group rg-zava-agent-wks-28102025

# Pobierz connection string
az postgres flexible-server show-connection-string \
  --server-name <your-postgres-server> \
  --database-name zava \
  --admin-user store_manager \
  --admin-password <your-password>

# Lub ręcznie:
# postgresql://store_manager:PASSWORD@SERVER.postgres.database.azure.com:5432/zava
```

**Skopiuj connection string i wklej do `deploy_to_azure.sh` w linii `POSTGRES_URL=`**

### 4. Uruchom wdrożenie
```bash
./deploy_to_azure.sh
```

Skrypt automatycznie:
- ✅ Utworzy Azure Container Registry
- ✅ Zbuduje obraz Docker
- ✅ Wyśle obraz do ACR
- ✅ Utworzy App Service Plan i Web App
- ✅ Skonfiguruje wszystkie zmienne
- ✅ Uruchomi aplikację

### 5. Sprawdź aplikację
Po zakończeniu wdrożenia otrzymasz URL:
```
https://webapp-zava-agent-wks-28102025.azurewebsites.net
```

Sprawdź health check:
```bash
curl https://webapp-zava-agent-wks-28102025.azurewebsites.net/health
```

### 6. (Opcjonalnie) Skonfiguruj PostgreSQL
Jeśli musisz dodać konfigurację bazy danych:

1. Edytuj `configure_database.sh`:
   ```bash
   POSTGRES_HOST="your-server.postgres.database.azure.com"
   POSTGRES_USER="username"
   POSTGRES_PASSWORD="password"
   ```

2. Uruchom:
   ```bash
   ./configure_database.sh
   ```

### 7. Monitoruj logi
```bash
# Logi na żywo
az webapp log tail \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025

# Lub w Azure Portal
# Resource Group > Web App > Monitoring > Log stream
```

## 🔄 Aktualizacja aplikacji

Po zmianach w kodzie:

### Opcja 1: Szybkie wdrożenie
```bash
./quick_deploy.sh
```

### Opcja 2: Pełne wdrożenie
```bash
./deploy_to_azure.sh
```

### Opcja 3: Ręcznie
```bash
# Build
docker build -t zava-web-app:latest .

# Push
az acr login --name acrzavaagent28102025
docker tag zava-web-app:latest acrzavaagent28102025.azurecr.io/zava-web-app:latest
docker push acrzavaagent28102025.azurecr.io/zava-web-app:latest

# Restart
az webapp restart \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025
```

## 🐛 Rozwiązywanie problemów

### Problem: ACR_NAME już zajęta
```bash
# W deploy_to_azure.sh zmień na unikalną nazwę:
ACR_NAME="acrzavaagent$(date +%s)"
```

### Problem: Aplikacja nie startuje
```bash
# Sprawdź logi
az webapp log tail --name webapp-zava-agent-wks-28102025 --resource-group rg-zava-agent-wks-28102025

# Sprawdź konfigurację
az webapp config appsettings list --name webapp-zava-agent-wks-28102025 --resource-group rg-zava-agent-wks-28102025
```

### Problem: 503 Service Unavailable
```bash
# Restart aplikacji
az webapp restart --name webapp-zava-agent-wks-28102025 --resource-group rg-zava-agent-wks-28102025

# Sprawdź czy kontener się uruchomił (czekaj 2-3 minuty)
curl https://webapp-zava-agent-wks-28102025.azurewebsites.net/health
```

## 📚 Więcej informacji

Szczegółowa dokumentacja: [DEPLOYMENT.md](DEPLOYMENT.md)

---

**Wskazówka**: Pierwsze wdrożenie może zająć 5-10 minut. Kolejne aktualizacje są szybsze (2-3 minuty).
