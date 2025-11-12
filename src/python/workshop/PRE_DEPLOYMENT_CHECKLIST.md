# ✅ Checklist przed wdrożeniem

Upewnij się, że wszystkie poniższe punkty są spełnione przed uruchomieniem `./deploy_to_azure.sh`

## 🔐 Azure Authentication

- [ ] Zalogowany do Azure CLI
  ```bash
  az login
  az account show  # Sprawdź czy jesteś zalogowany
  ```

- [ ] Wybrana odpowiednia subskrypcja
  ```bash
  az account set --subscription <subscription-id>
  ```

## 🗄️ PostgreSQL Database - **WYMAGANE dla MCP Server**

- [ ] Masz działający serwer Azure PostgreSQL
  ```bash
  # Sprawdź:
  ./find_postgres.sh
  ```

- [ ] Znasz connection string do PostgreSQL
  ```
  Format: postgresql://username:password@server.postgres.database.azure.com:5432/zava
  ```

- [ ] Connection string wpisany w `deploy_to_azure.sh`
  ```bash
  # Edytuj linię:
  POSTGRES_URL="postgresql://..."
  ```

- [ ] Firewall PostgreSQL zezwala na połączenia z Azure Services
  ```bash
  # Sprawdź reguły:
  az postgres flexible-server firewall-rule list \
    --name <server-name> \
    --resource-group rg-zava-agent-wks-28102025
  
  # Dodaj regułę dla Azure Services:
  az postgres flexible-server firewall-rule create \
    --name AllowAzureServices \
    --resource-group rg-zava-agent-wks-28102025 \
    --server-name <server-name> \
    --start-ip-address 0.0.0.0 \
    --end-ip-address 0.0.0.0
  ```

## 🤖 Azure AI Resources

- [ ] Azure AI Foundry Project istnieje
  - PROJECT_ENDPOINT skonfigurowany w `deploy_to_azure.sh`

- [ ] Model deployments są dostępne:
  - [ ] `gpt-4o-mini` (lub inny model GPT)
  - [ ] `text-embedding-3-small` (lub inny model embeddings)

## 📊 Application Insights

- [ ] Application Insights connection string skonfigurowany
  ```bash
  # Format:
  InstrumentationKey=xxx;IngestionEndpoint=https://...;LiveEndpoint=https://...;ApplicationId=xxx
  ```

## 🐳 Docker & Container Registry

- [ ] Docker jest zainstalowany i uruchomiony
  ```bash
  docker --version
  docker ps  # Powinno działać bez błędów
  ```

- [ ] Nazwa ACR (Container Registry) jest unikalna
  ```bash
  # W deploy_to_azure.sh:
  ACR_NAME="acrzavaagent28102025"  # Zmień jeśli zajęta!
  ```

## 🔧 Konfiguracja w deploy_to_azure.sh

- [ ] RESOURCE_GROUP = `rg-zava-agent-wks-28102025` (lub twoja grupa)
- [ ] APP_NAME = `webapp-zava-agent-wks-28102025` (lub twoja nazwa)
- [ ] ACR_NAME jest globalnie unikalna
- [ ] LOCATION = `polandcentral` (lub twoja lokalizacja)
- [ ] PROJECT_ENDPOINT jest poprawny
- [ ] GPT_MODEL_DEPLOYMENT_NAME jest poprawny
- [ ] EMBEDDING_MODEL_DEPLOYMENT_NAME jest poprawny
- [ ] APPLICATIONINSIGHTS_CONNECTION_STRING jest poprawny
- [ ] **POSTGRES_URL jest poprawny i testowany** ⚠️

## 💰 Azure Quota & Permissions

- [ ] Masz uprawnienia do tworzenia zasobów w resource group
- [ ] Masz dostępne quota dla:
  - [ ] Container Registry (Basic SKU)
  - [ ] App Service Plan (B1 SKU)
  - [ ] Web App

## 🧪 Opcjonalne - Test lokalny

- [ ] Przetestowałeś aplikację lokalnie przed wdrożeniem
  ```bash
  # Build
  docker build -t zava-web-app:latest .
  
  # Run
  docker run -p 8000:8000 \
    -e POSTGRES_URL="postgresql://..." \
    -e PROJECT_ENDPOINT="https://..." \
    -e APPLICATIONINSIGHTS_CONNECTION_STRING="..." \
    zava-web-app:latest
  
  # Test
  curl http://localhost:8000/health
  ```

---

## ✅ Wszystko gotowe?

Jeśli wszystkie powyższe punkty są zaznaczone, możesz uruchomić wdrożenie:

```bash
./deploy_to_azure.sh
```

## ⏱️ Oczekiwany czas wdrożenia

- Pierwsze wdrożenie: **5-10 minut**
- Kolejne aktualizacje: **2-3 minuty**

## 🆘 Problemy?

1. **ACR nazwa zajęta**: Zmień `ACR_NAME` w skrypcie
2. **PostgreSQL błąd połączenia**: Sprawdź firewall rules i connection string
3. **Timeout**: Zwiększ timeout w skrypcie lub spróbuj ponownie
4. **403 Forbidden**: Sprawdź uprawnienia w Azure
5. **Docker błędy**: Upewnij się że Docker daemon działa

Szczegóły: [DEPLOYMENT.md](DEPLOYMENT.md)
