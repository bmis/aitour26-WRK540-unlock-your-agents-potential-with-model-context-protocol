#!/bin/bash
# Ustaw te zmienne w terminalu przed uruchomieniem deploy_simple.sh
# NIE COMMITUJ tego pliku z prawdziwymi wartościami!

# ============================================
# WYMAGANE - Musisz je ustawić!
# ============================================

# Twój API Key z Azure AI Foundry
export AZURE_VOICELIVE_API_KEY="WPISZ_TUTAJ_SWÓJ_KLUCZ"

# Project Endpoint z Azure AI Foundry
export PROJECT_ENDPOINT="https://fdy-zava-agent-wks-28102025.services.ai.azure.com/api/projects/prj-zava-agent-wks-28102025"

# ============================================
# OPCJONALNE - Mają domyślne wartości
# ============================================

export GPT_MODEL_DEPLOYMENT_NAME="gpt-4o-mini"
export EMBEDDING_MODEL_DEPLOYMENT_NAME="text-embedding-3-small"
export APPLICATIONINSIGHTS_CONNECTION_STRING=""

# ============================================
# Azure Resources - Możesz zmienić jeśli potrzeba
# ============================================

export RESOURCE_GROUP="rg-zava-agent-wks-28102025"
export ACR_NAME="acrzavaagent28102025"
export LOCATION="polandcentral"

# ============================================
# JAK UŻYĆ:
# ============================================
# 
# Metoda 1: Source tego pliku
# -----------------------------
# 1. Edytuj ten plik i wpisz swój API_KEY
# 2. source ./set_env_vars.sh
# 3. ./deploy_simple.sh
#
# Metoda 2: Bezpośrednio w terminalu (ZALECANE)
# -----------------------------
# export AZURE_VOICELIVE_API_KEY="twój-klucz"
# export PROJECT_ENDPOINT="https://..."
# ./deploy_simple.sh
#
# Metoda 3: W jednej linii
# -----------------------------
# AZURE_VOICELIVE_API_KEY="twój-klucz" PROJECT_ENDPOINT="https://..." ./deploy_simple.sh
#
# ============================================

echo "✅ Zmienne środowiskowe ustawione:"
echo "   AZURE_VOICELIVE_API_KEY: ${AZURE_VOICELIVE_API_KEY:0:10}..."
echo "   PROJECT_ENDPOINT: $PROJECT_ENDPOINT"
echo "   GPT_MODEL: $GPT_MODEL_DEPLOYMENT_NAME"
echo ""
echo "Możesz teraz uruchomić: ./deploy_simple.sh"
