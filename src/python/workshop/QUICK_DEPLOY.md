# 🚀 Szybkie Wdrożenie - Tauron Agent z Avatarem

## Przed wdrożeniem

### 1. Pobierz wymagane dane z Azure

Będziesz potrzebować:

1. **API Key dla GPT Realtime**
   - Idź do Azure AI Foundry
   - Znajdź deployment `gpt-realtime`
   - Skopiuj API key

2. **Project Endpoint**
   - W Azure AI Foundry otwórz swój projekt
   - Skopiuj endpoint URL

### 2. Przygotuj plik konfiguracyjny

```bash
# Skopiuj przykładowy plik
cd /workspace/src/python/workshop
cp .env.deploy.example .env.deploy

# Edytuj i uzupełnij dane
nano .env.deploy
# lub
code .env.deploy
```

**Minimalnie wymagane:**
```bash
export AZURE_VOICELIVE_API_KEY="twój-klucz-api"
export PROJECT_ENDPOINT="https://your-foundry.services.ai.azure.com/api/projects/your-project"
```

### 3. Załaduj zmienne środowiskowe

```bash
source .env.deploy
```

### 4. Uruchom deployment

```bash
./deploy_simple.sh
```

## Co robi skrypt?

1. ✅ Waliduje wymagane zmienne środowiskowe
2. 🐳 Buduje obraz Docker z aplikacją
3. ⬆️ Wysyła obraz do Azure Container Registry
4. ☁️ Tworzy/aktualizuje Container App Environment
5. 🚀 Tworzy/aktualizuje Container App `ca-tauron-agent`
6. 🔐 Konfiguruje managed identity i uprawnienia (dla nowej app)
7. 🌐 Zwraca URL aplikacji

## Po wdrożeniu

Skrypt wyświetli URL aplikacji, np:
```
https://ca-tauron-agent.politehill-abc123.polandcentral.azurecontainerapps.io
```

### Dostępne endpointy:

- **`/avatar`** - 🎤 Avatar z voice assistant
- **`/`** - Główny interfejs czatu
- **`/health`** - Health check

## Testowanie

### 1. Sprawdź health

```bash
curl https://ca-tauron-agent.<your-url>.azurecontainerapps.io/health
```

### 2. Otwórz avatar

```bash
# W przeglądarce otwórz:
https://ca-tauron-agent.<your-url>.azurecontainerapps.io/avatar
```

### 3. Zobacz logi

```bash
az containerapp logs show \
    --name ca-tauron-agent \
    --resource-group rg-zava-agent-wks-28102025 \
    --follow
```

## Troubleshooting

### Problem: "Missing required environment variables"

**Rozwiązanie:**
```bash
# Sprawdź czy zmienne są ustawione
echo $AZURE_VOICELIVE_API_KEY
echo $PROJECT_ENDPOINT

# Jeśli puste, załaduj ponownie:
source .env.deploy
```

### Problem: Docker build fails

**Rozwiązanie:**
```bash
# Upewnij się że jesteś zalogowany do ACR
az acr login --name acrzavaagent28102025

# Sprawdź czy masz dostęp do ACR
az acr repository list --name acrzavaagent28102025
```

### Problem: Container App nie startuje

**Rozwiązanie:**
```bash
# Zobacz logi startowe
az containerapp logs show \
    --name ca-tauron-agent \
    --resource-group rg-zava-agent-wks-28102025 \
    --tail 100

# Sprawdź repliki
az containerapp replica list \
    --name ca-tauron-agent \
    --resource-group rg-zava-agent-wks-28102025
```

### Problem: Avatar nie działa (WebSocket error)

**Rozwiązanie:**
1. Sprawdź czy używasz HTTPS (nie HTTP)
2. Sprawdź czy masz dostęp do mikrofonu w przeglądarce
3. Zobacz logi WebSocket connection w DevTools

### Problem: Authentication errors

**Rozwiązanie:**
```bash
# Sprawdź managed identity
az containerapp show \
    --name ca-tauron-agent \
    --resource-group rg-zava-agent-wks-28102025 \
    --query "identity"

# Sprawdź role assignments
IDENTITY_ID=$(az containerapp show \
    --name ca-tauron-agent \
    --resource-group rg-zava-agent-wks-28102025 \
    --query "identity.principalId" -o tsv)

az role assignment list --assignee $IDENTITY_ID
```

## Aktualizacja aplikacji

Aby zaktualizować aplikację po zmianach w kodzie:

```bash
# 1. Załaduj zmienne (jeśli jeszcze nie są załadowane)
source .env.deploy

# 2. Uruchom ponownie deployment
./deploy_simple.sh
```

Skrypt automatycznie wykryje istniejącą aplikację i ją zaktualizuje.

## Usuwanie aplikacji

Jeśli chcesz usunąć Container App:

```bash
az containerapp delete \
    --name ca-tauron-agent \
    --resource-group rg-zava-agent-wks-28102025 \
    --yes
```

## Zmiana konfiguracji bez rebuildowania

Możesz zmienić zmienne środowiskowe bez rebuildowania obrazu:

```bash
az containerapp update \
    --name ca-tauron-agent \
    --resource-group rg-zava-agent-wks-28102025 \
    --set-env-vars \
        VOICELIVE_VOICE="en-US-JennyNeural"
```

## Bezpieczeństwo

⚠️ **WAŻNE:**
- Nie commituj pliku `.env.deploy` do Git!
- API key trzymaj w bezpiecznym miejscu
- W production używaj Azure Key Vault

## Pomoc

W razie problemów:
1. Zobacz logi: `az containerapp logs show --follow`
2. Sprawdź [VOICE_ASSISTANT_README.md](./VOICE_ASSISTANT_README.md)
3. Sprawdź status: `az containerapp show --name ca-tauron-agent`

---

**Gotowe! 🎉 Twój avatar z GPT Realtime API jest teraz w chmurze!**
