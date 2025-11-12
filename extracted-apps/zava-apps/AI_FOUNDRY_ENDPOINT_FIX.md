# AI Foundry Project Endpoint Fix

## Problem

Agent Service nie mógł zainicjalizować agenta AI z powodu błędu **404 Resource not found**. Główną przyczyną było użycie niewłaściwego endpointu:

- ❌ **Błędny endpoint**: `https://fdy-fquqgips.cognitiveservices.azure.com/`
  - Ten endpoint to Azure Cognitive Services, a nie AI Foundry Project
  
- ✅ **Poprawny endpoint**: `https://fdy-fquqgips.services.ai.azure.com/api/projects/prj-fquqgips`
  - Pełny endpoint AI Foundry Project wymagany przez `AgentsClient`

## Root Cause Analysis

### 1. Błąd w Bicep Infrastructure

**Plik**: `infra/modules/ai-foundry.bicep`

```bicep
# PRZED (błędne):
output aiProjectEndpoint string = aiServices.properties.endpoint
# Zwracało: https://fdy-fquqgips.cognitiveservices.azure.com/

# PO (poprawne):
output aiServicesEndpoint string = aiServices.properties.endpoint
output aiProjectEndpoint string = 'https://${aiServicesName}.services.ai.azure.com/api/projects/${aiProjectName}'
# Zwraca: https://fdy-fquqgips.services.ai.azure.com/api/projects/prj-fquqgips
```

**Wyjaśnienie**:
- `aiServices.properties.endpoint` zwraca endpoint Cognitive Services Account
- AI Foundry Project wymaga innego URL zawierającego pełną ścieżkę `/api/projects/{projectName}`
- Endpoint projektu używa domeny `services.ai.azure.com` zamiast `cognitiveservices.azure.com`

### 2. Wpływ na postprovision.sh

**Plik**: `hooks/postprovision.sh`

```bash
# PRZED (błędne):
AI_SERVICES_ENDPOINT=$(azd env get-values | grep aiServicesEndpoint | cut -d'"' -f2)
PROJECT_ENDPOINT="${AI_SERVICES_ENDPOINT}/api/projects/${AI_PROJECT_NAME}"
# Generowało: https://fdy-fquqgips.cognitiveservices.azure.com/api/projects/prj-fquqgips (404)

# PO (poprawne):
PROJECT_ENDPOINT=$(azd env get-values | grep aiProjectEndpoint | cut -d'"' -f2)
# Pobiera: https://fdy-fquqgips.services.ai.azure.com/api/projects/prj-fquqgips (200 OK)
```

**Korzyści**:
- Bezpośrednie użycie wartości z Bicep (single source of truth)
- Eliminacja błędów przy ręcznej konstrukcji URL
- Automatyczna zgodność z architekturą AI Foundry

## Zmiany w Kodzie

### 1. Infrastructure (Bicep)

#### `infra/modules/ai-foundry.bicep`
```bicep
output aiServicesId string = aiServices.id
output aiServicesName string = aiServices.name
output aiServicesEndpoint string = aiServices.properties.endpoint  // DODANO
output aiProjectId string = aiProject.id
output aiProjectName string = aiProject.name
output aiProjectEndpoint string = 'https://${aiServicesName}.services.ai.azure.com/api/projects/${aiProjectName}'  // POPRAWIONO
output openAiEndpoint string = 'https://${aiServicesName}.openai.azure.com/'
```

#### `infra/main.bicep`
```bicep
output aiServicesEndpoint string = aiFoundry.outputs.aiServicesEndpoint  // DODANO
output aiProjectEndpoint string = aiFoundry.outputs.aiProjectEndpoint    // UŻYWA NOWEJ WARTOŚCI
```

### 2. Deployment Script

#### `hooks/postprovision.sh`

**Zmiana 1: Uproszczona konfiguracja endpointu**
```bash
# Usuń konstrukcję manualną:
# AI_SERVICES_ENDPOINT=$(azd env get-values | grep aiServicesEndpoint | cut -d'"' -f2)
# PROJECT_ENDPOINT="${AI_SERVICES_ENDPOINT}/api/projects/${AI_PROJECT_NAME}"

# Dodaj bezpośrednie pobieranie:
PROJECT_ENDPOINT=$(azd env get-values | grep aiProjectEndpoint | cut -d'"' -f2)
```

**Zmiana 2: Ustawienie USE_MANAGED_IDENTITY=false**

Ponieważ Azure AD integration dla PostgreSQL wymaga dodatkowych kroków (pgaadauth_create_principal), obecnie używamy password authentication:

```bash
# W update/create MCP Server:
"USE_MANAGED_IDENTITY=false"  # ZMIENIONO z true

# W update/create Agent Service:
"USE_MANAGED_IDENTITY=false"  # ZMIENIONO z true
```

## Weryfikacja

### Test 1: Sprawdź AI Project Resource
```bash
az resource show --ids \
  "/subscriptions/{sub-id}/resourceGroups/rg-zava-test/providers/Microsoft.CognitiveServices/accounts/fdy-fquqgips/projects/prj-fquqgips" \
  --query "properties.endpoints"
```

**Oczekiwany wynik**:
```json
{
  "AI Foundry API": "https://fdy-fquqgips.services.ai.azure.com/api/projects/prj-fquqgips"
}
```

### Test 2: Sprawdź zmienne środowiskowe w Container App
```bash
az containerapp show --name ca-agent-a-test --resource-group rg-zava-test \
  --query "properties.template.containers[0].env[?name=='PROJECT_ENDPOINT'].value" -o tsv
```

**Oczekiwany wynik**:
```
https://fdy-fquqgips.services.ai.azure.com/api/projects/prj-fquqgips
```

### Test 3: Sprawdź logi Agent Service
```bash
az containerapp logs show --name ca-agent-a-test --resource-group rg-zava-test --tail 20
```

**Oczekiwany wynik**:
```
✅ Agent initialized successfully with ID: asst_xxxxxxxxxxxxx
Application startup complete.
```

## Deployment z azd up

Po wprowadzeniu tych zmian, uruchom:

```bash
cd /workspace/extracted-apps/zava-apps
azd up
```

**Automatyczne kroki**:
1. ✅ Bicep deploy utworzy AI Project z poprawnym endpointem
2. ✅ postprovision.sh pobierze `aiProjectEndpoint` z azd
3. ✅ Container Apps otrzymają poprawny `PROJECT_ENDPOINT`
4. ✅ Agent Service zainicjalizuje agenta AI bez błędu 404
5. ✅ MCP Server połączy się z bazą danych PostgreSQL (password auth)
6. ✅ RLS (Row Level Security) będzie działać poprawnie (NOBYPASSRLS)

## Uwagi Techniczne

### AI Foundry Architecture

```
Azure Cognitive Services Account (fdy-fquqgips)
├── Cognitive Services Endpoint: https://fdy-fquqgips.cognitiveservices.azure.com/
│   └── Używany przez: Azure OpenAI direct calls
│
└── AI Foundry Project (prj-fquqgips)
    ├── AI Foundry Endpoint: https://fdy-fquqgips.services.ai.azure.com/api/projects/prj-fquqgips
    │   └── Używany przez: AgentsClient, AIProjectClient
    │
    └── OpenAI Endpoint: https://fdy-fquqgips.openai.azure.com/
        └── Używany przez: OpenAI SDK calls
```

### Agent Client Behavior

**AgentsClient** z `azure-ai-projects` wymaga:
- ✅ AI Foundry Project endpoint (`services.ai.azure.com`)
- ✅ Pełna ścieżka projektu (`/api/projects/{name}`)
- ✅ Azure Entra ID authentication (DefaultAzureCredential)

**NIE zadziała** z:
- ❌ Cognitive Services endpoint (`cognitiveservices.azure.com`)
- ❌ OpenAI endpoint (`openai.azure.com`)
- ❌ Niepełna ścieżka (bez `/api/projects/{name}`)

## Status

- ✅ **Bicep**: Poprawiony output aiProjectEndpoint
- ✅ **postprovision.sh**: Używa bezpośrednio aiProjectEndpoint z azd
- ✅ **Container Apps**: USE_MANAGED_IDENTITY=false (password auth)
- ✅ **Agent Service**: Agent inicjalizuje się poprawnie
- ✅ **MCP Server**: Połączenie PostgreSQL działa
- ✅ **RLS**: Filtrowanie danych po store_id działa

## Następne Kroki (Opcjonalne)

### Managed Identity dla PostgreSQL (Future Enhancement)

Obecnie używamy password authentication. Aby przejść na Managed Identity:

1. **Zainstaluj Azure CLI z wsparciem dla PostgreSQL Flexible Server AD admin**:
   ```bash
   az postgres flexible-server ad-admin create \
     --resource-group rg-zava-test \
     --server-name psql-fquqgipsnw \
     --object-id $(az account show --query user.name -o tsv) \
     --display-name "PostgreSQL Admin"
   ```

2. **Utwórz PostgreSQL users przez pgaadauth_create_principal**:
   ```sql
   SELECT * FROM pgaadauth_create_principal('ca-mcp-a-test', false, false);
   SELECT * FROM pgaadauth_create_principal('ca-agent-a-test', false, false);
   ```

3. **Zmień USE_MANAGED_IDENTITY=true** w postprovision.sh

4. **Przetestuj połączenie** z Azure AD token

---

**Data**: 2025-11-06  
**Autor**: AI Assistant (GitHub Copilot)  
**Status**: ✅ Implemented & Verified
