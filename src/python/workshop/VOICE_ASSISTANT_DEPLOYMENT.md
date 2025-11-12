# Konfiguracja GPT Realtime API dla Container App

Ten dokument opisuje, jak wdrożyć aplikację z obsługą avatara i GPT Realtime API do Azure Container Apps.

## Wymagania

1. Azure AI Foundry z deployment `gpt-realtime`
2. Endpoint: `https://msagthack-aifoundry-rm7skdlxswyss.cognitiveservices.azure.com/`
3. API Key dla GPT Realtime

## Zmienne środowiskowe

Do pliku `.env` dodaj następujące zmienne:

```bash
# Istniejące zmienne
PROJECT_ENDPOINT="<your_project_endpoint>"
GPT_MODEL_DEPLOYMENT_NAME="<your_model_deployment_name>"
EMBEDDING_MODEL_DEPLOYMENT_NAME="<your_embedding_model_deployment_name>"
APPLICATIONINSIGHTS_CONNECTION_STRING="<your_application_insights_connection_string>"

# Nowe zmienne dla GPT Realtime API
AZURE_VOICELIVE_ENDPOINT="https://msagthack-aifoundry-rm7skdlxswyss.cognitiveservices.azure.com/openai/realtime?api-version=2024-10-01-preview&deployment=gpt-realtime"
AZURE_VOICELIVE_API_KEY="<your_api_key>"
VOICELIVE_MODEL="gpt-realtime"
VOICELIVE_VOICE="en-US-AvaNeural"
```

## Wdrożenie do Container App

### 1. Zaktualizuj skrypt deploy_to_container_apps.sh

```bash
#!/bin/bash
# Deploy z GPT Realtime API support

CONTAINER_APP_NAME="ca-tauron-agent"

# Pobierz istniejące zmienne + dodaj nowe
az containerapp update \
    --name $CONTAINER_APP_NAME \
    --resource-group $RESOURCE_GROUP \
    --set-env-vars \
        PROJECT_ENDPOINT="$PROJECT_ENDPOINT" \
        GPT_MODEL_DEPLOYMENT_NAME="$GPT_MODEL" \
        EMBEDDING_MODEL_DEPLOYMENT_NAME="$EMBEDDING_MODEL" \
        APPLICATIONINSIGHTS_CONNECTION_STRING="$APPINSIGHTS_CS" \
        AZURE_VOICELIVE_ENDPOINT="https://msagthack-aifoundry-rm7skdlxswyss.cognitiveservices.azure.com/openai/realtime?api-version=2024-10-01-preview&deployment=gpt-realtime" \
        AZURE_VOICELIVE_API_KEY="<your_api_key>" \
        VOICELIVE_MODEL="gpt-realtime" \
        VOICELIVE_VOICE="en-US-AvaNeural" \
        PORT="8000"
```

### 2. Użyj nowego skryptu wdrożeniowego

Użyj `deploy_container_app_with_voice.sh` który zawiera wszystkie niezbędne zmienne.

## Dostęp do avatara

Po wdrożeniu, avatar będzie dostępny pod:

```
https://ca-tauron-agent.<region>.azurecontainerapps.io/avatar
```

## Funkcje avatara

1. **Real-time audio streaming** - komunikacja głosowa w czasie rzeczywistym
2. **Wizualizacja** - animowany avatar reagujący na głos
3. **WebSocket connection** - dwukierunkowa komunikacja audio
4. **Auto VAD** - automatyczne wykrywanie mowy

## Testowanie lokalnie

```bash
# 1. Ustaw zmienne środowiskowe
export AZURE_VOICELIVE_ENDPOINT="https://msagthack-aifoundry-rm7skdlxswyss.cognitiveservices.azure.com/openai/realtime?api-version=2024-10-01-preview&deployment=gpt-realtime"
export AZURE_VOICELIVE_API_KEY="<your_api_key>"
export VOICELIVE_MODEL="gpt-realtime"
export VOICELIVE_VOICE="en-US-AvaNeural"

# 2. Zainstaluj zależności
pip install -r requirements.in

# 3. Uruchom aplikację
cd src/python/workshop
python app.py

# 4. Otwórz w przeglądarce
# http://localhost:8006/avatar
```

## Troubleshooting

### Brak połączenia WebSocket

Sprawdź, czy Container App ma włączone WebSocket:

```bash
az containerapp ingress show \
    --name ca-tauron-agent \
    --resource-group $RESOURCE_GROUP
```

### Błędy audio

1. Sprawdź permissions w przeglądarce (mikrofon)
2. Użyj HTTPS (wymagane dla WebRTC)
3. Sprawdź logi: `az containerapp logs show --name ca-tauron-agent --follow`

### API Key errors

Upewnij się, że klucz API jest poprawny i ma dostęp do deployment `gpt-realtime`.

## Bezpieczeństwo

**WAŻNE**: Nie commituj API key do repozytorium! Używaj:

1. Azure Key Vault dla production
2. Container App secrets
3. Environment variables w deployment pipeline

```bash
# Przykład z Key Vault
az containerapp update \
    --name ca-tauron-agent \
    --resource-group $RESOURCE_GROUP \
    --secrets voicelive-api-key=keyvaultref:<key-vault-uri>,identityref:<identity>
```
