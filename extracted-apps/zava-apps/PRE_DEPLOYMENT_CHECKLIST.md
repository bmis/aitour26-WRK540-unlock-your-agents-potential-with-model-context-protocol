# ✅ Pre-Deployment Checklist dla `azd up`

**Data:** 2025-11-07  
**Projekt:** zava-apps  
**Środowisko:** zava-test  

---

## 📋 Status Przed Deployment

### ✅ Co Jest OK

1. **Bicep Infrastructure** ✅
   - `/workspace/extracted-apps/zava-apps/infra/main.bicep` - poprawny
   - AI Foundry endpoint poprawnie skonstruowany: `https://${aiServicesName}.services.ai.azure.com/api/projects/${aiProjectName}`
   - PostgreSQL z generowanym hasłem
   - Container Apps Environment
   - Container Registry

2. **Branding i UI** ✅
   - `agent-service/workshop/static/index.html`:
     - Tytuł: "Asystent Sprzedaży" ✅
     - Asystent: "Emilka" ✅ (5 wystąpień)
   - `agent-service/workshop/static/styles.css`:
     - Kolor niebieski (#1e88e5, #1565c0) ✅

3. **Kod Aplikacji** ✅
   - `agent-service/workshop/app.py`:
     - Line 622: `uvicorn.run(app, host="0.0.0.0", port=port)` ✅ CRITICAL!
     - RLS users: 9 sklepów (Seattle, Bellevue, etc.) ✅
     - Voice instructions: Emilka, DIY products ✅

4. **Postprovision Script** ✅
   - Docker build & push ✅
   - Container Apps create/update ✅
   - RBAC assignments ✅
   - Database restore ✅
   - RLS enforcement (NOBYPASSRLS) ✅ Line 464

5. **Istniejące Środowisko** ✅
   - `azd env list` pokazuje: `zava-test` ✅
   - Resource Group: `rg-zava-test` istnieje ✅
   - ACR: `acrfquqgipsnwx.azurecr.io` działa ✅

---

## ⚠️ Co Wymaga Naprawy

### 1. **Brakujący VOICELIVE_MODEL** ❌

**Problem:**  
W `hooks/postprovision.sh` brakuje zmiennej środowiskowej `VOICELIVE_MODEL=gpt-realtime`

**Lokalizacja do naprawy:**
- Line ~126 (update existing app)
- Line ~175 (create new app)

**Co dodać:**
```bash
"VOICELIVE_MODEL=gpt-realtime" \
```

Dodaj po linii `"VOICELIVE_VOICE=pl-PL-ZofiaNeural" \`

---

## 🔍 Co Sprawdzić Po Deployment

### 1. Container Apps Health
```bash
# Agent Service
curl https://ca-agent-a-test.jollyground-8e1ed9c4.swedencentral.azurecontainerapps.io/health

# Oczekiwane: "Agent service is healthy"
```

### 2. RLS Users Endpoint
```bash
curl https://ca-agent-a-test.jollyground-8e1ed9c4.swedencentral.azurecontainerapps.io/agent/rls-users

# Oczekiwane: JSON z 9 userami (Head Office, Seattle, Bellevue, ...)
```

### 3. PostgreSQL RLS Enforcement
```bash
# Podłącz się do bazy i sprawdź:
SELECT rolname, rolbypassrls FROM pg_roles WHERE rolname = 'zavaadmin';

# Oczekiwane: zavaadmin | f (false = RLS enforced)
```

### 4. Environment Variables
```bash
az containerapp show --name ca-agent-a-test --resource-group rg-zava-test \
  --query "properties.template.containers[0].env" -o json | grep VOICELIVE_MODEL

# Powinno pokazać: "VOICELIVE_MODEL": "gpt-realtime"
```

### 5. UI Test
- Otwórz: https://ca-agent-a-test.jollyground-8e1ed9c4.swedencentral.azurecontainerapps.io/
- Sprawdź:
  - ✅ Tytuł: "Asystent Sprzedaży"
  - ✅ Avatar: "Emilka"
  - ✅ Kolor: Niebieski
  - ✅ RLS users loading w settings

### 6. Managed Identity Authentication Test ⚠️ CRITICAL
```bash
# Sprawdź czy MI users mają mapping do Object IDs
TOKEN=$(az account get-access-token --resource-type oss-rdbms --query accessToken -o tsv)
PGPASSWORD="$TOKEN" psql "host=psql-xxx.postgres.database.azure.com dbname=postgres user=admin@xxx.onmicrosoft.com sslmode=require" \
  -c "SELECT rolname, objectid, principaltype FROM pgaadauth_list_principals(false) WHERE rolname LIKE 'ca-%';"

# Oczekiwane: ca-mcp-a-test i ca-agent-a-test z objectid (UUID) i principaltype='service'
# Jeśli brak → PROBLEM! Zobacz "Problem 6" w sekcji "Znane Problemy"
```

### 7. Path Resolution Test ✅ AUTOMATIC
```bash
# Hooki automatycznie używają ścieżek absolutnych - nie wymaga testowania
# Jeśli chcesz zweryfikować:
cd /workspace/extracted-apps/zava-apps
bash -c '
SCRIPT_DIR="$(cd "$(dirname "hooks/postprovision.sh")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
echo "PROJECT_DIR: $PROJECT_DIR"
ls -lh "$PROJECT_DIR/database.backup"
'

# Oczekiwane: 
# PROJECT_DIR: /workspace/extracted-apps/zava-apps
# -rw-rw-rw- 1 vscode vscode 12M ... database.backup
```

### 8. Voice Assistant Test
- Kliknij: "🎤 Połącz i Rozmawiaj"
- Powiedz: "Cześć, jak masz na imię?"
- Oczekiwane: Emilka przedstawi się

---

## 🚀 Deployment Steps

### Krok 1: Napraw VOICELIVE_MODEL
```bash
cd /workspace/extracted-apps/zava-apps
# Edytuj hooks/postprovision.sh (dodaj VOICELIVE_MODEL)
```

### Krok 2: (Opcjonalnie) Usuń Istniejące Zasoby
```bash
# UWAGA: To usunie WSZYSTKO!
az group delete --name rg-zava-test --yes --no-wait

# Poczekaj ~5 minut aż grupa zasobów zostanie usunięta
az group exists --name rg-zava-test
# Powinno zwrócić: false
```

### Krok 3: Wyczyść Środowisko AZD (Opcjonalnie)
```bash
cd /workspace/extracted-apps/zava-apps
azd env select zava-test
azd down --purge --force
```

### Krok 4: Uruchom Fresh Deployment
```bash
cd /workspace/extracted-apps/zava-apps
azd up
```

**Co się wydarzy:**
1. ✅ Utworzy Resource Group `rg-zava-test`
2. ✅ Wdroży infrastructure (Bicep):
   - PostgreSQL Flexible Server
   - AI Services + AI Foundry Project
   - Container Registry
   - Container Apps Environment
   - Application Insights
3. ✅ Uruchomi `hooks/postprovision.sh`:
   - Zbuduje Docker images
   - Wypchnie do ACR
   - Utworzy Container Apps
   - Przywróci bazę danych
   - Skonfiguruje RLS (NOBYPASSRLS)
   - Ustawi RBAC

**Czas trwania:** ~15-20 minut

---

## 📝 Zmienne Środowiskowe Po Deployment

### Agent Service
```bash
MCP_SERVER_URL=https://ca-mcp-a-test.[...]/mcp
PROJECT_ENDPOINT=https://fdy-[...].services.ai.azure.com/api/projects/prj-[...]
POSTGRES_URL=postgresql://psql-[...].postgres.database.azure.com:5432/zava?sslmode=require
GPT_MODEL_DEPLOYMENT_NAME=gpt-4o-mini
EMBEDDING_MODEL_DEPLOYMENT_NAME=text-embedding-3-small
AZURE_VOICELIVE_ENDPOINT=https://fdy-[...].cognitiveservices.azure.com/openai/realtime?api-version=2024-10-01-preview&deployment=gpt-realtime
AZURE_VOICELIVE_API_KEY=[AUTO-GENERATED]
VOICELIVE_MODEL=gpt-realtime
VOICELIVE_VOICE=pl-PL-ZofiaNeural
# NOTE: Uses Azure Managed Identity for PostgreSQL authentication (no password needed)
```

### MCP Server
```bash
POSTGRES_URL=postgresql://psql-[...].postgres.database.azure.com:5432/zava?sslmode=require
PROJECT_ENDPOINT=https://fdy-[...].services.ai.azure.com/api/projects/prj-[...]
EMBEDDING_MODEL_DEPLOYMENT=text-embedding-3-small
PORT=8000
# NOTE: Uses Azure Managed Identity for PostgreSQL authentication (no password needed)
```

---

## ⚠️ Znane Problemy i Rozwiązania

### Problem 1: Container nie startuje - "PortIsLoopback"
**Przyczyna:** `uvicorn.run(app, host="127.0.0.1", ...)`  
**Rozwiązanie:** Zmienić na `host="0.0.0.0"` ✅ ALREADY FIXED

### Problem 2: RLS nie filtruje danych
**Przyczyna:** `zavaadmin` ma `rolbypassrls=true`  
**Rozwiązanie:** `ALTER ROLE zavaadmin NOBYPASSRLS;` ✅ IN POSTPROVISION

### Problem 3: Agent creation fails (404)
**Przyczyna:** PROJECT_ENDPOINT używa Cognitive Services URL  
**Rozwiązanie:** Używać AI Foundry URL ✅ FIXED IN BICEP

### Problem 4: Voice assistant nie działa
**Przyczyna:** Brak `VOICELIVE_MODEL` ❌ NEEDS FIX  
**Rozwiązanie:** Dodać do postprovision.sh

### Problem 5: Deployment Hook Path Issues ✅ FIXED

**Objaw:**
```
./database.backup: No such file or directory
Cannot find Dockerfile at: mcp-server/Dockerfile
cd: mcp-server: No such file or directory
```

**Przyczyna:**  
Deployment hooks (`preprovision.sh` i `postprovision.sh`) używały ścieżek relatywnych (`./database.backup`, `cd mcp-server`), które działały tylko gdy `azd` było uruchamiane z głównego katalogu projektu. Jeśli `azd up` zostało wywołane z innego katalogu lub working directory się zmienił podczas wykonywania, pliki nie mogły zostać znalezione.

**Rozwiązanie:** ✅ **Zaimplementowane - Ścieżki Absolutne**

W obu hookach dodano automatyczne wykrywanie lokalizacji projektu:

```bash
#!/bin/bash

# Determine script and project directories
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

# Wszystkie ścieżki teraz używają zmiennych:
BACKUP_FILE="$PROJECT_DIR/database.backup"           # Było: ./database.backup
cd "$PROJECT_DIR/mcp-server"                         # Było: cd mcp-server
cd "$PROJECT_DIR/agent-service"                      # Było: cd agent-service
```

**Co zostało naprawione:**

1. **Path Resolution Variables** (oba hooki, linie 5-6):
   - `SCRIPT_DIR` - katalog gdzie znajduje się hook
   - `PROJECT_DIR` - główny katalog projektu (jeden poziom wyżej)

2. **Database Backup Path** (postprovision.sh, linia ~469):
   - **Przed:** `BACKUP_FILE="./database.backup"`
   - **Po:** `BACKUP_FILE="$PROJECT_DIR/database.backup"`

3. **Docker Build Paths** (oba hooki):
   - **Przed:** `cd mcp-server`, `cd ../agent-service`, `cd ..`
   - **Po:** `cd "$PROJECT_DIR/mcp-server"`, `cd "$PROJECT_DIR/agent-service"`, `cd "$PROJECT_DIR"`

**Weryfikacja:**
```bash
# Test path resolution
cd /workspace/extracted-apps/zava-apps
bash -c '
SCRIPT_DIR="$(cd "$(dirname "hooks/postprovision.sh")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
echo "SCRIPT_DIR: $SCRIPT_DIR"
echo "PROJECT_DIR: $PROJECT_DIR"
BACKUP_FILE="$PROJECT_DIR/database.backup"
echo "BACKUP_FILE: $BACKUP_FILE"
ls -lh "$BACKUP_FILE"
'

# Oczekiwany output:
# SCRIPT_DIR: /workspace/extracted-apps/zava-apps/hooks
# PROJECT_DIR: /workspace/extracted-apps/zava-apps
# BACKUP_FILE: /workspace/extracted-apps/zava-apps/database.backup
# -rw-rw-rw- 1 vscode vscode 12M Nov 6 13:10 /workspace/extracted-apps/zava-apps/database.backup
```

**Korzyści:**
- ✅ `azd up` działa niezależnie od katalogu z którego jest wywołane
- ✅ Hooki nie zawodzą jeśli `cd` zmieni working directory
- ✅ Backup restoration zawsze znajduje plik bazy danych
- ✅ Docker builds zawsze znajdują Dockerfile
- ✅ Działa w środowiskach CI/CD, kontenerach, i różnych shellach

**WAŻNE:**  
To rozwiązanie jest już zaimplementowane w aktualnych wersjach `hooks/preprovision.sh` i `hooks/postprovision.sh`. Nie wymaga żadnych dodatkowych działań - deployment będzie działał poprawnie od razu.

### Problem 6: Managed Identity Authentication Failed ⚠️ CRITICAL

### Problem 6: Managed Identity Authentication Failed ⚠️ CRITICAL

**Objaw:**
```
✅ Successfully obtained Azure AD token for PostgreSQL
❌ Failed to create PostgreSQL pool: password authentication failed for user "ca-mcp-a-test"
```

**Przyczyna:**  
Użytkownicy Managed Identity utworzeni przez `pgaadauth_create_principal('<name>', false, false)` w bazie `postgres` **NIE mają mappingu Object ID → username** w PostgreSQL. Bez tego mappingu PostgreSQL nie może zweryfikować tokenu Azure AD.

**Weryfikacja problemu:**
```bash
# Sprawdź czy role mają mapping do Azure AD Object IDs
TOKEN=$(az account get-access-token --resource-type oss-rdbms --query accessToken -o tsv)
PGPASSWORD="$TOKEN" psql "host=psql-xxx.postgres.database.azure.com dbname=postgres user=admin@xxx.onmicrosoft.com sslmode=require" \
  -c "SELECT * FROM pgaadauth_list_principals(false);"

# Jeśli ca-mcp-a-test i ca-agent-a-test NIE SĄ na liście → brak mappingu!
```

**Rozwiązanie krok po kroku:**

1. **Pobierz Object IDs Managed Identity z Container Apps:**
```bash
MI_MCP=$(az containerapp show --name ca-mcp-a-test --resource-group rg-zava-test \
  --query "identity.principalId" -o tsv)
MI_AGENT=$(az containerapp show --name ca-agent-a-test --resource-group rg-zava-test \
  --query "identity.principalId" -o tsv)

echo "MCP Server MI Object ID: $MI_MCP"
echo "Agent Service MI Object ID: $MI_AGENT"
```

2. **Usuń stare role (jeśli istnieją bez mappingu):**
```bash
TOKEN=$(az account get-access-token --resource-type oss-rdbms --query accessToken -o tsv)
PGPASSWORD="$TOKEN" psql "host=psql-xxx.postgres.database.azure.com dbname=postgres user=admin@xxx.onmicrosoft.com sslmode=require" <<SQL
DROP ROLE IF EXISTS "ca-mcp-a-test";
DROP ROLE IF EXISTS "ca-agent-a-test";
SQL
```

3. **Utwórz nowe role Z Object ID mappingiem:**
```bash
TOKEN=$(az account get-access-token --resource-type oss-rdbms --query accessToken -o tsv)
PGPASSWORD="$TOKEN" psql "host=psql-xxx.postgres.database.azure.com dbname=postgres user=admin@xxx.onmicrosoft.com sslmode=require" <<SQL
-- Użyj pgaadauth_create_principal_with_oid dla prawidłowego mappingu
SELECT * FROM pgaadauth_create_principal_with_oid('ca-mcp-a-test', '$MI_MCP', 'service', false, false);
SELECT * FROM pgaadauth_create_principal_with_oid('ca-agent-a-test', '$MI_AGENT', 'service', false, false);

-- Weryfikacja mappingu
SELECT rolname, objectid, principaltype FROM pgaadauth_list_principals(false) 
WHERE rolname IN ('ca-mcp-a-test', 'ca-agent-a-test');
SQL
```

4. **Nadaj uprawnienia w bazie docelowej (zava):**
```bash
TOKEN=$(az account get-access-token --resource-type oss-rdbms --query accessToken -o tsv)
PGPASSWORD="$TOKEN" psql "host=psql-xxx.postgres.database.azure.com dbname=zava user=admin@xxx.onmicrosoft.com sslmode=require" <<SQL
GRANT CONNECT ON DATABASE zava TO "ca-mcp-a-test", "ca-agent-a-test";
GRANT USAGE ON SCHEMA public, retail TO "ca-mcp-a-test", "ca-agent-a-test";
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO "ca-mcp-a-test", "ca-agent-a-test";
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA retail TO "ca-mcp-a-test", "ca-agent-a-test";
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO "ca-mcp-a-test", "ca-agent-a-test";
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA retail TO "ca-mcp-a-test", "ca-agent-a-test";

ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO "ca-mcp-a-test", "ca-agent-a-test";
ALTER DEFAULT PRIVILEGES IN SCHEMA retail GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO "ca-mcp-a-test", "ca-agent-a-test";
SQL
```

5. **Zrestartuj Container Apps:**
```bash
az containerapp update --name ca-mcp-a-test --resource-group rg-zava-test \
  --image acrxxxnwx.azurecr.io/zava-mcp-server:latest

az containerapp update --name ca-agent-a-test --resource-group rg-zava-test \
  --image acrxxxnwx.azurecr.io/zava-agent-service:latest
```

6. **Weryfikacja sukcesu:**
```bash
# Sprawdź logi - powinny pokazać:
az containerapp logs show --name ca-mcp-a-test --resource-group rg-zava-test --tail 30

# Oczekiwany output:
# ✅ Successfully obtained Azure AD token for PostgreSQL
# ✅ Using Managed Identity for psql-xxx.postgres.database.azure.com:5432/zava
# ✅ PostgreSQL connection pool created
```

**WAŻNE:**  
- `pgaadauth_create_principal()` tworzy rolę ale **bez mappingu Object ID**
- `pgaadauth_create_principal_with_oid()` tworzy rolę **z mappingiem Object ID** ✅
- Bez mappingu token Azure AD jest odrzucany przez PostgreSQL
- Rozszerzenie `pgaadauth` musi być zainstalowane w bazie `postgres` (NIE w `zava`)
- Funkcje `pgaadauth_*` działają TYLKO w bazie `postgres`
- Uprawnienia (GRANT) nadajemy w bazie docelowej (`zava`)

**Automatyczne rozwiązanie w postprovision.sh:** ✅ **ZAIMPLEMENTOWANE**

Aktualny `hooks/postprovision.sh` już zawiera automatyczną konfigurację Managed Identity z Object ID mappingiem (PHASE 3.5, linie ~290-395):

```bash
# Get Managed Identity Object IDs from Container Apps
MCP_OBJECT_ID=$(az containerapp show --name "$MCP_SERVER_NAME" --resource-group "$RG_NAME" \
  --query "identity.principalId" -o tsv 2>/dev/null || echo "")
AGENT_OBJECT_ID=$(az containerapp show --name "$AGENT_SERVICE_NAME" --resource-group "$RG_NAME" \
  --query "identity.principalId" -o tsv 2>/dev/null || echo "")

if [ -n "$MCP_OBJECT_ID" ] && [ -n "$AGENT_OBJECT_ID" ]; then
  echo "Creating Managed Identity users WITH Object ID mapping..."
  
  # Create users in 'postgres' database with Object ID mapping
  PGPASSWORD="$ADMIN_TOKEN" psql "$POSTGRES_ADMIN_URL_POSTGRES" <<SQL
    DROP ROLE IF EXISTS "${MCP_SERVER_NAME}";
    DROP ROLE IF EXISTS "${AGENT_SERVICE_NAME}";
    SELECT * FROM pgaadauth_create_principal_with_oid('${MCP_SERVER_NAME}', '${MCP_OBJECT_ID}', 'service', false, false);
    SELECT * FROM pgaadauth_create_principal_with_oid('${AGENT_SERVICE_NAME}', '${AGENT_OBJECT_ID}', 'service', false, false);
    
    -- Grant membership to zava_agent role
    GRANT zava_agent TO "${MCP_SERVER_NAME}";
    GRANT zava_agent TO "${AGENT_SERVICE_NAME}";
    
    -- Verify mapping created
    SELECT rolname, objectid, principaltype FROM pgaadauth_list_principals(false) 
    WHERE rolname IN ('${MCP_SERVER_NAME}', '${AGENT_SERVICE_NAME}');
SQL
  
  # Grant permissions in 'zava' database
  PGPASSWORD="$ADMIN_TOKEN" psql "$POSTGRES_ADMIN_URL" <<SQL
    GRANT CONNECT ON DATABASE ${DB_NAME} TO "${MCP_SERVER_NAME}", "${AGENT_SERVICE_NAME}";
    GRANT USAGE ON SCHEMA public, retail TO "${MCP_SERVER_NAME}", "${AGENT_SERVICE_NAME}";
    GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO "${MCP_SERVER_NAME}", "${AGENT_SERVICE_NAME}";
    GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA retail TO "${MCP_SERVER_NAME}", "${AGENT_SERVICE_NAME}";
    GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO "${MCP_SERVER_NAME}", "${AGENT_SERVICE_NAME}";
    GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA retail TO "${MCP_SERVER_NAME}", "${AGENT_SERVICE_NAME}";
    
    ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO "${MCP_SERVER_NAME}", "${AGENT_SERVICE_NAME}";
    ALTER DEFAULT PRIVILEGES IN SCHEMA retail GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO "${MCP_SERVER_NAME}", "${AGENT_SERVICE_NAME}";
SQL
  
  echo "✅ Managed Identity users created with Object ID mapping and permissions granted"
else
  echo "⚠️ Warning: Could not retrieve Container App Object IDs. MI users not created."
  echo "   This is expected if Container Apps don't exist yet. They will be created later."
fi
```

**Co to rozwiązanie robi:**
1. ✅ Pobiera Object IDs z Managed Identity Container Apps
2. ✅ Usuwa stare role (jeśli istnieją)
3. ✅ Tworzy nowe role Z mappingiem Object ID w bazie `postgres`
4. ✅ Nadaje membership do `zava_agent` role
5. ✅ Weryfikuje mapping
6. ✅ Nadaje uprawnienia w bazie `zava`
7. ✅ Obsługuje przypadek gdy Container Apps jeszcze nie istnieją

**Dla nowych deploymentów:**
- ✅ `azd up` automatycznie skonfiguruje wszystko poprawnie
- ✅ Nie wymaga żadnych ręcznych kroków

**Dla istniejących środowisk:**
- ⚠️ Jeśli MI users były utworzone przed tą poprawką, użyj kroków 1-6 powyżej
- ⚠️ Lub usuń i odtwórz środowisko (`azd down --purge && azd up`)

---

## 📊 Oczekiwane Wyniki

Po pomyślnym `azd up`:

```
✅ Resource Group: rg-{environmentName} (np. rg-zava-test)
✅ PostgreSQL: psql-{environmentName}-{uniqueSuffix} (np. psql-zava-test-abc1234567)
✅ AI Services: fdy-{environmentName}-{uniqueSuffix} (np. fdy-zava-test-xyz12345)
✅ AI Project: prj-{environmentName}-{uniqueSuffix} (np. prj-zava-test-xyz12345)
✅ Container Registry: acr{environmentName}{uniqueSuffix} (np. acrzavatestdef12345)
✅ Container Apps Environment: cae-{environmentName}-{uniqueSuffix} (np. cae-zava-test-ghi12345)
✅ Log Analytics: log-{environmentName}-{uniqueSuffix} (np. log-zava-test-ghi12345)
✅ Application Insights: appi-{environmentName}-{uniqueSuffix} (np. appi-zava-test-ghi12345)
✅ Container Apps:
   - ca-mcp-a-{environmentName} (np. ca-mcp-a-test) (0.5 CPU, 1Gi RAM)
   - ca-agent-a-{environmentName} (np. ca-agent-a-test) (1 CPU, 2Gi RAM)
✅ Database zava:
   - Schema: retail
   - 10 tables
   - RLS enforced
   - Products, orders, customers restored
```

**Korzyści nazewnictwa:**
- ✅ Wszystkie zasoby zawierają nazwę środowiska dla łatwej identyfikacji
- ✅ Można utworzyć wiele środowisk (test, prod, dev) bez konfliktów nazw
- ✅ Zgodność z Azure naming conventions
- ✅ Uniqueness zapewniona przez `uniqueString(resourceGroup().id)`

---

## 🔧 Quick Fix Commands

### Dodaj VOICELIVE_MODEL ręcznie (jeśli zapomniałeś)
```bash
az containerapp update --name ca-agent-a-test \
  --resource-group rg-zava-test \
  --set-env-vars "VOICELIVE_MODEL=gpt-realtime"
```

### Zrestartuj Container App
```bash
az containerapp revision restart \
  --name ca-agent-a-test \
  --resource-group rg-zava-test
```

### Sprawdź logi
```bash
az containerapp logs show \
  --name ca-agent-a-test \
  --resource-group rg-zava-test \
  --tail 50
```

---

## ✅ Final Checklist Before `azd up`

- [ ] Naprawiono `VOICELIVE_MODEL` w postprovision.sh
- [ ] Zweryfikowano branding (Emilka, Asystent Sprzedaży, niebieski)
- [ ] Zweryfikowano `uvicorn.run(app, host="0.0.0.0", ...)`
- [ ] Zweryfikowano RLS NOBYPASSRLS w postprovision
- [ ] **Zweryfikowano `pgaadauth_create_principal_with_oid` w postprovision** ⚠️ CRITICAL (✅ ZAIMPLEMENTOWANE)
- [ ] **Zweryfikowano path resolution w hookach** ✅ ZAIMPLEMENTOWANE
- [ ] Przeczytano ENVIRONMENT_CONFIG.md
- [ ] Gotowy backup database.backup w katalogu projektu (✅ 12MB, zweryfikowany)

**UWAGA dla istniejących środowisk:**
- ⚠️ Jeśli używasz środowiska z Container Apps utworzonymi przed 2025-11-07, **MUSISZ** ręcznie naprawić Managed Identity mapping (patrz Problem 6, kroki 1-6)
- ✅ Dla nowych deploymentów (`azd up` po 2025-11-07): wszystko działa automatycznie!

---

**Gotowy do deployment!** 🚀
