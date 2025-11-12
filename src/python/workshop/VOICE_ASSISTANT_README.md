# Tauron Asystent Głosowy z Avatarem

Integracja GPT Realtime API z avatarem dla aplikacji Tauron Agent.

## 🎯 Funkcje

- ✅ **Real-time voice conversation** - rozmowa głosowa w czasie rzeczywistym
- ✅ **Animowany avatar** - wizualna reprezentacja asystenta
- ✅ **WebSocket streaming** - dwukierunkowa komunikacja audio
- ✅ **Auto VAD** - automatyczne wykrywanie mowy użytkownika
- ✅ **Interruption handling** - możliwość przerywania asystenta
- ✅ **PCM16 audio** - 24kHz mono audio dla najlepszej jakości

## 🏗️ Architektura

```
┌─────────────────┐         WebSocket          ┌──────────────────┐
│  Frontend       │◄─────────────────────────►│  FastAPI Backend │
│  (avatar.html)  │   PCM16 Audio Streaming    │  (app.py)        │
└─────────────────┘                            └──────────────────┘
                                                         │
                                                         ▼
                                               ┌──────────────────┐
                                               │ Voice Assistant  │
                                               │ (voice_assistant)│
                                               └──────────────────┘
                                                         │
                                                         ▼
                                               ┌──────────────────┐
                                               │ Azure AI Foundry │
                                               │ GPT Realtime API │
                                               └──────────────────┘
```

## 📋 Wymagania

### Azure Resources
- Azure AI Foundry hub
- GPT Realtime deployment (`gpt-realtime`)
- Azure Container App lub App Service
- Application Insights (opcjonalnie)

### Lokalne
- Python 3.10+
- Docker (dla Container Apps)
- Mikrofon i głośniki
- Przeglądarka z WebRTC support (Chrome, Edge, Firefox)

## 🚀 Szybki Start

### 1. Konfiguracja zmiennych środowiskowych

Skopiuj `.env.example` do `.env` i uzupełnij:

```bash
cp .env.example .env
```

W pliku `.env` ustaw:

```bash
# Azure AI Foundry
PROJECT_ENDPOINT="https://your-project.cognitiveservices.azure.com/"
GPT_MODEL_DEPLOYMENT_NAME="gpt-4o-mini"
EMBEDDING_MODEL_DEPLOYMENT_NAME="text-embedding-3-small"
APPLICATIONINSIGHTS_CONNECTION_STRING="InstrumentationKey=..."

# GPT Realtime API
AZURE_VOICELIVE_ENDPOINT="https://msagthack-aifoundry-rm7skdlxswyss.cognitiveservices.azure.com/openai/realtime?api-version=2024-10-01-preview&deployment=gpt-realtime"
AZURE_VOICELIVE_API_KEY="your-api-key-here"
VOICELIVE_MODEL="gpt-realtime"
VOICELIVE_VOICE="en-US-AvaNeural"
```

### 2. Instalacja zależności

```bash
pip install -r requirements.in
```

Lub skompiluj requirements:
```bash
pip install pip-tools
pip-compile requirements.in -o requirements.lock.txt
pip install -r requirements.lock.txt
```

### 3. Uruchomienie lokalnie

```bash
cd src/python/workshop
python app.py
```

Aplikacja uruchomi się na `http://localhost:8006`

**Dostępne endpointy:**
- `http://localhost:8006/` - główny interfejs czatu
- `http://localhost:8006/avatar` - **interfejs avatara z głosem** 🎤
- `http://localhost:8006/health` - health check
- `ws://localhost:8006/ws/voice` - WebSocket dla audio

### 4. Testowanie avatara

1. Otwórz `http://localhost:8006/avatar` w przeglądarce
2. Zezwól na dostęp do mikrofonu
3. Kliknij "Rozpocznij rozmowę"
4. Zacznij mówić - asystent automatycznie wykryje Twoją mówę
5. Słuchaj odpowiedzi asystenta

## 🐳 Wdrożenie do Azure Container Apps

### Przygotowanie

Ustaw wymagane zmienne:

```bash
export AZURE_VOICELIVE_API_KEY="your-api-key"
export RESOURCE_GROUP="rg-zava-agent-wks-28102025"
export ACR_NAME="acrzavaagent28102025"
```

### Wdrożenie

```bash
cd src/python/workshop
./deploy_container_app_with_voice.sh
```

Skrypt automatycznie:
1. Zbuduje obraz Docker
2. Wypchnę obraz do ACR
3. Utworzy/zaktualizuje Container App
4. Skonfiguruje wszystkie zmienne środowiskowe
5. Ustawi uprawnienia managed identity

### Po wdrożeniu

Aplikacja będzie dostępna pod:

```
https://ca-tauron-agent.<region>.azurecontainerapps.io/avatar
```

## 🎨 Dostosowanie avatara

### Zmiana głosu

W pliku `.env` zmień `VOICELIVE_VOICE`:

**Azure Neural Voices (polecane):**
- `en-US-AvaNeural` - Ava (kobieta, przyjazny)
- `en-US-JennyNeural` - Jenny (kobieta, profesjonalny)
- `en-US-GuyNeural` - Guy (mężczyzna, ciepły)

**OpenAI Voices:**
- `alloy` - neutralny
- `echo` - męski
- `fable` - ekspresyjny
- `onyx` - głęboki
- `nova` - przyjazny
- `shimmer` - jasny

### Zmiana instrukcji

W `avatar.html` lub w WebSocket connection możesz zmienić system prompt:

```javascript
ws.send(JSON.stringify({
    type: 'configure',
    instructions: 'Twoje własne instrukcje dla asystenta...'
}));
```

### Customizacja UI

Edytuj `static/avatar.html`:
- Kolory: zaktualizuj CSS gradients
- Logo: zmień `<img src="...">`
- Animacje: modyfikuj `@keyframes`

## 🔧 Troubleshooting

### Brak połączenia WebSocket

**Problem:** WebSocket connection failed

**Rozwiązanie:**
```bash
# Sprawdź czy Container App ma włączone WebSocket
az containerapp ingress show \
    --name ca-tauron-agent \
    --resource-group $RESOURCE_GROUP

# Upewnij się że używasz HTTPS (nie HTTP)
```

### Błąd mikrofonu

**Problem:** Cannot access microphone

**Rozwiązanie:**
- Sprawdź uprawnienia przeglądarki
- Użyj HTTPS (wymagane przez WebRTC)
- Sprawdź czy mikrofon działa w innych aplikacjach

### API Key errors

**Problem:** 401 Unauthorized lub 403 Forbidden

**Rozwiązanie:**
```bash
# Sprawdź czy klucz jest poprawny
echo $AZURE_VOICELIVE_API_KEY

# Sprawdź dostęp do deployment
az cognitiveservices account deployment show \
    --name msagthack-aifoundry-rm7skdlxswyss \
    --resource-group $RESOURCE_GROUP \
    --deployment-name gpt-realtime
```

### Audio quality issues

**Problem:** Słaba jakość audio lub opóźnienia

**Rozwiązanie:**
- Sprawdź połączenie internetowe
- Zmniejsz chunk_size w `voice_assistant.py`
- Użyj lepszej jakości mikrofonu
- Sprawdź CPU usage na Container App

### Container App logs

```bash
# Real-time logs
az containerapp logs show \
    --name ca-tauron-agent \
    --resource-group $RESOURCE_GROUP \
    --follow

# Errors only
az containerapp logs show \
    --name ca-tauron-agent \
    --resource-group $RESOURCE_GROUP \
    --follow \
    | grep ERROR
```

## 📊 Monitoring

### Application Insights

Wszystkie eventy są logowane do Application Insights:

```kql
traces
| where message contains "VoiceLive" or message contains "voice_assistant"
| project timestamp, message, severityLevel
| order by timestamp desc
```

### WebSocket connections

```kql
requests
| where url endsWith "/ws/voice"
| summarize count() by bin(timestamp, 1h)
| render timechart
```

## 🔐 Bezpieczeństwo

### Best Practices

1. **Nigdy nie commituj API key** do Git
2. Używaj **Azure Key Vault** w production:

```bash
# Przykład z Key Vault
az containerapp secret set \
    --name ca-tauron-agent \
    --resource-group $RESOURCE_GROUP \
    --secrets voicelive-api-key=keyvaultref:<vault-uri>,identityref:<identity>
```

3. **Rotacja kluczy** co 90 dni
4. **Ogranicz CORS** tylko do zaufanych domen
5. **Rate limiting** dla WebSocket connections

### Environment Variables Security

W production używaj:
```bash
# Container App secrets (nie env vars!)
az containerapp secret set \
    --name ca-tauron-agent \
    --resource-group $RESOURCE_GROUP \
    --secrets \
        voicelive-api-key=$AZURE_VOICELIVE_API_KEY

# Następnie użyj w env vars
az containerapp update \
    --name ca-tauron-agent \
    --resource-group $RESOURCE_GROUP \
    --set-env-vars AZURE_VOICELIVE_API_KEY=secretref:voicelive-api-key
```

## 📚 Dodatkowe Zasoby

- [Azure AI Foundry Docs](https://learn.microsoft.com/azure/ai-studio/)
- [GPT Realtime API Reference](https://platform.openai.com/docs/guides/realtime)
- [Azure Container Apps Docs](https://learn.microsoft.com/azure/container-apps/)
- [WebSocket API](https://developer.mozilla.org/en-US/docs/Web/API/WebSocket)

## 🤝 Wsparcie

W przypadku problemów:
1. Sprawdź [Troubleshooting](#troubleshooting)
2. Zobacz logs: `az containerapp logs show --follow`
3. Sprawdź [Issues](../../issues)
4. Otwórz nowy Issue z szczegółami

## 📝 License

Ten projekt jest częścią warsztatu Tauron AI Agent.

---

**Zbudowane z ❤️ używając Azure AI Foundry, FastAPI, i GPT Realtime API**
