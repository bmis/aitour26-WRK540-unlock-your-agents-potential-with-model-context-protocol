# Azure CLI - Przydatne Komendy

## Zarządzanie App Service

### Informacje o aplikacji
```bash
# Pokaż szczegóły Web App
az webapp show \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025

# Pokaż URL aplikacji
az webapp show \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025 \
  --query defaultHostName -o tsv

# Sprawdź stan aplikacji
az webapp show \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025 \
  --query state -o tsv
```

### Zarządzanie aplikacją
```bash
# Start
az webapp start \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025

# Stop
az webapp stop \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025

# Restart
az webapp restart \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025

# Delete
az webapp delete \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025
```

## Logi i Diagnostyka

### Streaming logs
```bash
# Logi na żywo
az webapp log tail \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025

# Tylko błędy
az webapp log tail \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025 \
  | grep -i error
```

### Pobierz logi
```bash
# Pobierz wszystkie logi jako ZIP
az webapp log download \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025 \
  --log-file webapp-logs.zip
```

### Konfiguracja logowania
```bash
# Włącz logowanie
az webapp log config \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025 \
  --docker-container-logging filesystem \
  --level verbose

# Sprawdź konfigurację logowania
az webapp log show \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025
```

## Zmienne Środowiskowe

### Lista ustawień
```bash
# Wszystkie ustawienia
az webapp config appsettings list \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025

# W formacie table
az webapp config appsettings list \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025 \
  --output table

# Konkretne ustawienie
az webapp config appsettings list \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025 \
  --query "[?name=='PORT'].value" -o tsv
```

### Dodaj/zaktualizuj ustawienia
```bash
# Pojedyncze ustawienie
az webapp config appsettings set \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025 \
  --settings KEY=VALUE

# Wiele ustawień
az webapp config appsettings set \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025 \
  --settings \
    KEY1=VALUE1 \
    KEY2=VALUE2 \
    KEY3=VALUE3
```

### Usuń ustawienie
```bash
az webapp config appsettings delete \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025 \
  --setting-names KEY1 KEY2
```

## Container Registry

### Informacje o ACR
```bash
# Lista rejestrów
az acr list --resource-group rg-zava-agent-wks-28102025 --output table

# Szczegóły rejestru
az acr show --name acrzavaagent28102025 --resource-group rg-zava-agent-wks-28102025

# Login server
az acr show --name acrzavaagent28102025 --query loginServer -o tsv
```

### Zarządzanie obrazami
```bash
# Lista repozytoriów
az acr repository list --name acrzavaagent28102025 --output table

# Lista tagów dla obrazu
az acr repository show-tags \
  --name acrzavaagent28102025 \
  --repository zava-web-app \
  --output table

# Usuń tag
az acr repository delete \
  --name acrzavaagent28102025 \
  --image zava-web-app:old-tag \
  --yes
```

### Credentials
```bash
# Pokaż credentials (username/password)
az acr credential show --name acrzavaagent28102025

# Odnów password
az acr credential renew \
  --name acrzavaagent28102025 \
  --password-name password
```

## Konfiguracja Kontenera

### Ustawienia kontenera
```bash
# Pokaż konfigurację kontenera
az webapp config container show \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025

# Zmień obraz
az webapp config container set \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025 \
  --docker-custom-image-name acrzavaagent28102025.azurecr.io/zava-web-app:latest
```

### Continuous Deployment
```bash
# Włącz webhook dla CD
az webapp deployment container config \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025 \
  --enable-cd true

# Pokaż webhook URL
az webapp deployment container show-cd-url \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025
```

## Skalowanie

### App Service Plan
```bash
# Pokaż szczegóły planu
az appservice plan show \
  --name webapp-zava-agent-wks-28102025-plan \
  --resource-group rg-zava-agent-wks-28102025

# Scale up (zmiana SKU)
az appservice plan update \
  --name webapp-zava-agent-wks-28102025-plan \
  --resource-group rg-zava-agent-wks-28102025 \
  --sku P1V2

# Scale out (liczba instancji)
az appservice plan update \
  --name webapp-zava-agent-wks-28102025-plan \
  --resource-group rg-zava-agent-wks-28102025 \
  --number-of-workers 3
```

### Auto-scaling
```bash
# Włącz auto-scaling
az monitor autoscale create \
  --resource-group rg-zava-agent-wks-28102025 \
  --resource webapp-zava-agent-wks-28102025-plan \
  --resource-type Microsoft.Web/serverfarms \
  --name autoscale-plan \
  --min-count 1 \
  --max-count 5 \
  --count 1

# Dodaj regułę scale-out (CPU > 70%)
az monitor autoscale rule create \
  --resource-group rg-zava-agent-wks-28102025 \
  --autoscale-name autoscale-plan \
  --condition "Percentage CPU > 70 avg 5m" \
  --scale out 1
```

## SSH i Debugging

### SSH do kontenera
```bash
# Otwórz SSH session (jeśli włączone)
az webapp ssh \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025
```

### Wykonaj komendę w kontenerze
```bash
# Przykład: sprawdź wersję Pythona
az webapp ssh \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025 \
  --command "python --version"
```

## Networking

### Outbound IPs
```bash
# Pokaż możliwe outbound IP
az webapp show \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025 \
  --query possibleOutboundIpAddresses -o tsv

# Aktualne outbound IP
az webapp show \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025 \
  --query outboundIpAddresses -o tsv
```

### CORS
```bash
# Dodaj CORS origin
az webapp cors add \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025 \
  --allowed-origins "https://example.com"

# Pokaż CORS settings
az webapp cors show \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025

# Usuń CORS origin
az webapp cors remove \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025 \
  --allowed-origins "https://example.com"
```

## Managed Identity

### Włącz Managed Identity
```bash
# System-assigned identity
az webapp identity assign \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025

# Pobierz Principal ID
az webapp identity show \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025 \
  --query principalId -o tsv
```

### Przypisz rolę
```bash
# Przykład: Cognitive Services User
IDENTITY_ID=$(az webapp identity show \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025 \
  --query principalId -o tsv)

az role assignment create \
  --assignee $IDENTITY_ID \
  --role "Cognitive Services User" \
  --scope /subscriptions/<subscription-id>/resourceGroups/rg-zava-agent-wks-28102025
```

## Metryki i Monitoring

### Metryki w czasie rzeczywistym
```bash
# CPU percentage
az monitor metrics list \
  --resource /subscriptions/<subscription-id>/resourceGroups/rg-zava-agent-wks-28102025/providers/Microsoft.Web/sites/webapp-zava-agent-wks-28102025 \
  --metric "CpuPercentage" \
  --start-time $(date -u -d '1 hour ago' +%Y-%m-%dT%H:%M:%SZ) \
  --interval PT1M

# Memory usage
az monitor metrics list \
  --resource /subscriptions/<subscription-id>/resourceGroups/rg-zava-agent-wks-28102025/providers/Microsoft.Web/sites/webapp-zava-agent-wks-28102025 \
  --metric "MemoryPercentage" \
  --start-time $(date -u -d '1 hour ago' +%Y-%m-%dT%H:%M:%SZ) \
  --interval PT1M
```

## Backup i Restore

### Utwórz backup
```bash
# Konfiguruj backup
az webapp config backup create \
  --resource-group rg-zava-agent-wks-28102025 \
  --webapp-name webapp-zava-agent-wks-28102025 \
  --container-url "<storage-account-sas-url>" \
  --backup-name backup-$(date +%Y%m%d)
```

## Przydatne Aliasy

Dodaj do `~/.bashrc` lub `~/.zshrc`:

```bash
# Szybkie aliasy
alias webapp-logs="az webapp log tail --name webapp-zava-agent-wks-28102025 --resource-group rg-zava-agent-wks-28102025"
alias webapp-restart="az webapp restart --name webapp-zava-agent-wks-28102025 --resource-group rg-zava-agent-wks-28102025"
alias webapp-status="az webapp show --name webapp-zava-agent-wks-28102025 --resource-group rg-zava-agent-wks-28102025 --query state -o tsv"
alias webapp-url="echo https://$(az webapp show --name webapp-zava-agent-wks-28102025 --resource-group rg-zava-agent-wks-28102025 --query defaultHostName -o tsv)"
```

## Cleanup

### Usuń wszystkie zasoby
```bash
# Usuń App Service
az webapp delete \
  --name webapp-zava-agent-wks-28102025 \
  --resource-group rg-zava-agent-wks-28102025

# Usuń App Service Plan
az appservice plan delete \
  --name webapp-zava-agent-wks-28102025-plan \
  --resource-group rg-zava-agent-wks-28102025 \
  --yes

# Usuń Container Registry
az acr delete \
  --name acrzavaagent28102025 \
  --resource-group rg-zava-agent-wks-28102025 \
  --yes

# Lub usuń całą Resource Group (OSTROŻNIE!)
# az group delete --name rg-zava-agent-wks-28102025 --yes
```
