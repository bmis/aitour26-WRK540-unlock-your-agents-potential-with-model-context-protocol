# ⚠️ UWAGA - To jest tylko Web Frontend

Ten katalog zawiera **tylko interfejs webowy (UI)** który komunikuje się z osobnym Agent Service.

## 🎯 Czego potrzebujesz?

Do pełnego wdrożenia powinieneś wdrożyć **Agent Service**, nie tylko frontend!

```bash
cd /workspace/src/python/workshop
./deploy_to_azure.sh
```

## 📁 Różnica między komponentami

| Komponent | Lokalizacja | Co zawiera |
|-----------|-------------|------------|
| **Agent Service** ⭐ | `src/python/workshop/` | Pełna aplikacja: AI Agent + MCP Server + REST API |
| Web Frontend | `src/shared/webapp/` | Tylko UI (HTML/CSS/JS) |

## 🏗️ Architektura

### Prawidłowa (wdróż Agent Service):
```
Browser → Agent Service Container
            ├─ FastAPI UI
            ├─ Azure AI Agent
            ├─ MCP Server
            └─ PostgreSQL
```

### Nieprawidłowa (tylko Web Frontend):
```
Browser → Web Frontend → ❌ Agent Service (brak!)
```

## ✅ Poprawne kroki wdrożenia

1. **Wdróż Agent Service** (zawiera wszystko):
   ```bash
   cd /workspace/src/python/workshop
   ./deploy_to_azure.sh
   ```

2. (Opcjonalnie) Jeśli chcesz osobny frontend i backend:
   - Najpierw wdróż Agent Service
   - Potem wdróż Web Frontend i ustaw `AGENT_SERVICE_URL`

## 🐛 Jeśli widzisz błąd "Error checking health of agent service"

To oznacza że wdrożono tylko Web Frontend. Rozwiązanie:

```bash
# Przejdź do właściwego katalogu
cd /workspace/src/python/workshop

# Wdróż pełną aplikację
./deploy_to_azure.sh
```

## 📚 Dokumentacja

Zobacz: `/workspace/src/python/workshop/README_DEPLOYMENT.md`
