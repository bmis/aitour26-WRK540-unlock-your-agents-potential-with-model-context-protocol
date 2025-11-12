# Azure AI Agent Web Application

Aplikacja webowa do interakcji z agentem AI opartym na Azure AI Foundry.

## 🚀 Szybki Start

**WAŻNE: Przed wdrożeniem musisz skonfigurować PostgreSQL connection string!**

```bash
# 1. Znajdź informacje o PostgreSQL
cd src/shared/webapp
./find_postgres.sh

# 2. Edytuj deploy_to_azure.sh i ustaw POSTGRES_URL

# 3. Wdróż aplikację
./deploy_to_azure.sh
```

📖 **[Szczegółowa instrukcja wdrożenia](QUICKSTART.md)**

## 📁 Pliki

| Plik | Opis |
|------|------|
| `app.py` | Główna aplikacja FastAPI |
| `otel.py` | Konfiguracja OpenTelemetry |
| `Dockerfile` | Definicja obrazu Docker |
| `requirements.txt` | Zależności Python |
| `deploy_to_azure.sh` | Automatyczne wdrożenie do Azure |
| `quick_deploy.sh` | Szybka aktualizacja aplikacji |
| `find_postgres.sh` | 🔍 **Pomocnik** - znajdź PostgreSQL connection string |
| `configure_database.sh` | Konfiguracja PostgreSQL |
| `startup.sh` | Skrypt startowy dla kontenera |

## 📚 Dokumentacja

- **[QUICKSTART.md](QUICKSTART.md)** - Szybkie wdrożenie krok po kroku
- **[DEPLOYMENT.md](DEPLOYMENT.md)** - Pełna dokumentacja wdrożenia
- **[AZURE_CLI_CHEATSHEET.md](AZURE_CLI_CHEATSHEET.md)** - Przydatne komendy Azure CLI
- **[.env.example](.env.example)** - Przykładowe zmienne środowiskowe

## 🔧 Wymagania

- Azure CLI (`az`)
- Docker
- Konto Azure z aktywną subskrypcją
- Azure AI Foundry Project
- **Azure Database for PostgreSQL** (Flexible Server) - wymagane dla serwera MCP
  - Baza danych: `zava`
  - User: `store_manager` (lub inny)
  - Firewall musi zezwalać na połączenia z App Service

## ⚙️ Konfiguracja

Przed wdrożeniem skonfiguruj zmienne w `deploy_to_azure.sh`:
- Resource Group
- App Name  
- Container Registry Name (musi być globalnie unikalna!)
- **PostgreSQL Connection String** - ⚠️ **WYMAGANE!**
  ```bash
  # Użyj pomocniczego skryptu:
  ./find_postgres.sh
  
  # Lub ręcznie:
  POSTGRES_URL="postgresql://user:pass@server.postgres.database.azure.com:5432/zava"
  ```
- Project Endpoint
- Application Insights Connection String

## 🌐 Architektura

```
Web Browser → Azure App Service (Docker Container)
                ↓
          FastAPI Application
                ↓
          Azure AI Foundry
                ↓
       Azure PostgreSQL Database
                ↓
      Application Insights
```

## 💡 Funkcje

- ✅ Streaming chat interface
- ✅ File upload support
- ✅ Row-Level Security (RLS) for multi-tenant data
- ✅ OpenTelemetry monitoring
- ✅ Health check endpoint
- ✅ Static file serving

## 🐛 Rozwiązywanie problemów

```bash
# Sprawdź logi
az webapp log tail --name <app-name> --resource-group <rg-name>

# Restart aplikacji
az webapp restart --name <app-name> --resource-group <rg-name>

# Sprawdź health
curl https://<app-name>.azurewebsites.net/health
```

## 📞 Wsparcie

Zobacz dokumentację lub skontaktuj się z zespołem DevOps.

---

**Wersja**: 1.0.0  
**Ostatnia aktualizacja**: Październik 2025
