# 🚀 Wdrożenie do Container App - Proste Kroki

## 📋 Czego potrzebujesz

1. **API Key** - z Azure AI Foundry (deployment: gpt-realtime)
2. **Project Endpoint** - URL Twojego projektu w AI Foundry

## 🎯 Szybkie Wdrożenie (3 kroki)

### Krok 1: Ustaw zmienne w terminalu

```bash
cd /workspace/src/python/workshop

# Ustaw swój API key
export AZURE_VOICELIVE_API_KEY="twój-prawdziwy-klucz-api"

# Ustaw endpoint (lub zostaw domyślny)
export PROJECT_ENDPOINT="https://fdy-zava-agent-wks-28102025.services.ai.azure.com/api/projects/prj-zava-agent-wks-28102025"
```

### Krok 2: Uruchom deployment

```bash
./deploy_simple.sh
```

### Krok 3: Otwórz aplikację

Po zakończeniu deploymentu, skrypt pokaże URL:
```
https://ca-tauron-agent.xxxxx.polandcentral.azurecontainerapps.io/avatar
```

## 🎤 Dostęp do Avatara

Po wdrożeniu:
```
https://ca-tauron-agent.<region>.azurecontainerapps.io/avatar
```

## 📝 Gdzie są zmienne?

**Zmienne są ustawione bezpośrednio w Container App**, nie w pliku .env!

Możesz je zobaczyć/edytować:

### Azure Portal:
1. Idź do Container App `ca-tauron-agent`
2. Settings → Environment variables
3. Zobacz wszystkie ustawione zmienne

### Azure CLI:
```bash
# Zobacz zmienne
az containerapp show \
    --name ca-tauron-agent \
    --resource-group rg-zava-agent-wks-28102025 \
    --query "properties.template.containers[0].env"

# Zmień zmienną (np. voice)
az containerapp update \
    --name ca-tauron-agent \
    --resource-group rg-zava-agent-wks-28102025 \
    --set-env-vars VOICELIVE_VOICE="en-US-JennyNeural"
```

## 🔄 Aktualizacja zmiennych bez rebuildowania

Jeśli chcesz zmienić tylko zmienne (bez nowego kodu):

```bash
az containerapp update \
    --name ca-tauron-agent \
    --resource-group rg-zava-agent-wks-28102025 \
    --set-env-vars \
        AZURE_VOICELIVE_API_KEY="nowy-klucz" \
        VOICELIVE_VOICE="en-US-GuyNeural"
```

Container App automatycznie zrestartuje się z nowymi zmiennymi.

## 🔐 Secrets w Container App (Zalecane dla production)

Dla lepszego bezpieczeństwa, użyj secrets zamiast zwykłych env vars:

```bash
# 1. Dodaj secret
az containerapp secret set \
    --name ca-tauron-agent \
    --resource-group rg-zava-agent-wks-28102025 \
    --secrets voicelive-api-key="twój-klucz"

# 2. Użyj secret w env var
az containerapp update \
    --name ca-tauron-agent \
    --resource-group rg-zava-agent-wks-28102025 \
    --set-env-vars AZURE_VOICELIVE_API_KEY=secretref:voicelive-api-key
```

## 📊 Monitorowanie

### Zobacz logi:
```bash
az containerapp logs show \
    --name ca-tauron-agent \
    --resource-group rg-zava-agent-wks-28102025 \
    --follow
```

### Sprawdź status:
```bash
az containerapp show \
    --name ca-tauron-agent \
    --resource-group rg-zava-agent-wks-28102025 \
    --query "properties.runningStatus"
```

### Health check:
```bash
curl https://ca-tauron-agent.<your-url>.azurecontainerapps.io/health
```

## ❓ FAQ

### Q: Gdzie są przechowywane zmienne?
**A:** Bezpośrednio w Container App jako Environment Variables. Nie ma żadnego pliku .env w kontenerze.

### Q: Jak zmienić API key?
**A:** 
```bash
az containerapp update \
    --name ca-tauron-agent \
    --resource-group rg-zava-agent-wks-28102025 \
    --set-env-vars AZURE_VOICELIVE_API_KEY="nowy-klucz"
```

### Q: Jak zmienić głos asystenta?
**A:** 
```bash
az containerapp update \
    --name ca-tauron-agent \
    --resource-group rg-zava-agent-wks-28102025 \
    --set-env-vars VOICELIVE_VOICE="en-US-JennyNeural"
```

Dostępne głosy:
- `en-US-AvaNeural` (domyślny, kobieta)
- `en-US-JennyNeural` (kobieta, profesjonalny)
- `en-US-GuyNeural` (mężczyzna)
- `alloy`, `echo`, `fable`, `onyx`, `nova`, `shimmer` (OpenAI)

### Q: Czy mogę zobaczyć zmienne w Azure Portal?
**A:** Tak! Container App → Settings → Environment variables

### Q: Co się stanie jeśli nie ustawię APPLICATIONINSIGHTS_CONNECTION_STRING?
**A:** Aplikacja będzie działać, ale bez telemetrii. To opcjonalne.

## 🛠️ Troubleshooting

### "Missing required environment variables"
Upewnij się że ustawiłeś:
```bash
export AZURE_VOICELIVE_API_KEY="..."
export PROJECT_ENDPOINT="..."
```

### Container App nie startuje
```bash
# Zobacz szczegółowe logi
az containerapp logs show \
    --name ca-tauron-agent \
    --resource-group rg-zava-agent-wks-28102025 \
    --tail 100

# Sprawdź czy zmienne są ustawione
az containerapp show \
    --name ca-tauron-agent \
    --resource-group rg-zava-agent-wks-28102025 \
    --query "properties.template.containers[0].env"
```

### Brak dostępu do mikrofonu
- Użyj HTTPS (nie HTTP)
- Zezwól na dostęp do mikrofonu w przeglądarce

## 🎉 Gotowe!

Teraz masz:
- ✅ Aplikację w Container App
- ✅ Zmienne ustawione w Azure (nie w .env)
- ✅ Avatar z GPT Realtime API
- ✅ Łatwa aktualizacja zmiennych

---

**Pytania? Zobacz logi lub sprawdź status aplikacji!**
