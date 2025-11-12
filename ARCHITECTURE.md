# Architektura Rozwiązania - Zava Agent z MCP i PostgreSQL

## Przegląd Systemu

System Zava Agent to zaawansowana aplikacja AI wykorzystująca Azure AI Foundry Agent Service, Model Context Protocol (MCP) oraz PostgreSQL do analizy sprzedaży i wsparcia klientów w firmie Tauron.

## Diagram Architektury

```mermaid
graph TB
    subgraph "Warstwa Klienta"
        A[Web Browser]
        A1[Chat Interface]
        A2[Voice Assistant<br/>Avatar WebRTC]
    end

    subgraph "Warstwa Aplikacji - FastAPI"
        B[app.py<br/>FastAPI Server]
        B1[REST API Endpoints]
        B2[WebSocket /ws/voice]
        B3[AgentManager]
        B4[ChatManager]
        B5[VoiceAssistant]
    end

    subgraph "Azure AI Services"
        C[Azure AI Foundry<br/>Agent Service]
        C1[GPT-4o-mini Model]
        C2[text-embedding-3-small]
        D[Azure OpenAI<br/>Realtime API<br/>Voice/Avatar]
        E[Application Insights<br/>Monitoring & Tracing]
    end

    subgraph "Model Context Protocol"
        F[MCP Server<br/>mcp_server_sales_analysis.py]
        F1[get_multiple_table_schemas]
        F2[execute_sales_query]
        F3[get_current_utc_date]
        F4[semantic_search_products]
    end

    subgraph "Warstwa Danych"
        G[(PostgreSQL 17<br/>pgvector)]
        G1[Row Level Security<br/>RLS]
        G2[Semantic Search<br/>pgvector extension]
        G3[Product Data]
        G4[Sales Data]
        G5[Store Locations]
    end

    subgraph "Infrastructure as Code"
        H[Azure Bicep Templates]
        H1[main.bicep]
        H2[foundry.bicep]
        H3[foundry-project.bicep]
        H4[foundry-model-deployment.bicep]
        H5[application-insights.bicep]
    end

    subgraph "Data Generation"
        I[Data Pipeline]
        I1[generate_zava_postgres.py]
        I2[add_embeddings.py]
        I3[RAFT Generator<br/>Knowledge Base]
    end

    %% Połączenia - Warstwa Klienta
    A --> A1
    A --> A2
    A1 --> B1
    A2 --> B2

    %% Połączenia - FastAPI
    B --> B1
    B --> B2
    B --> B3
    B --> B4
    B --> B5
    B3 --> C
    B4 --> C
    B5 --> D

    %% Połączenia - Azure AI
    C --> C1
    C --> C2
    C --> F
    B --> E
    C --> E

    %% Połączenia - MCP
    F --> F1
    F --> F2
    F --> F3
    F --> F4
    F1 --> G
    F2 --> G
    F4 --> G2

    %% Połączenia - Database
    G --> G1
    G --> G2
    G --> G3
    G --> G4
    G --> G5

    %% Połączenia - IaC
    H --> H1
    H --> H2
    H --> H3
    H --> H4
    H --> H5
    H1 -.deploy.-> C
    H1 -.deploy.-> E

    %% Połączenia - Data
    I --> I1
    I --> I2
    I --> I3
    I1 --> G
    I2 --> G2
    I3 --> G3

    %% Style
    classDef azure fill:#0078D4,stroke:#fff,stroke-width:2px,color:#fff
    classDef database fill:#336791,stroke:#fff,stroke-width:2px,color:#fff
    classDef app fill:#68217A,stroke:#fff,stroke-width:2px,color:#fff
    classDef mcp fill:#FF6B6B,stroke:#fff,stroke-width:2px,color:#fff
    classDef infra fill:#107C10,stroke:#fff,stroke-width:2px,color:#fff
    classDef client fill:#FFB900,stroke:#fff,stroke-width:2px,color:#000

    class C,C1,C2,D,E azure
    class G,G1,G2,G3,G4,G5 database
    class B,B1,B2,B3,B4,B5 app
    class F,F1,F2,F3,F4 mcp
    class H,H1,H2,H3,H4,H5 infra
    class A,A1,A2 client
```

## Szczegółowy Opis Komponentów

### 1. Warstwa Klienta
- **Web Browser**: Interfejs użytkownika dostępny przez przeglądarkę
  - **Chat Interface**: Tekstowy interfejs czatu (index.html)
  - **Voice Assistant Avatar**: Interfejs głosowy z awatarem wykorzystujący WebRTC (avatar_main.html, avatar_chat.html)

### 2. Warstwa Aplikacji (FastAPI)
- **app.py**: Główny serwer aplikacji FastAPI
  - Port: 8006
  - Obsługuje REST API i WebSocket
  
- **Komponenty**:
  - **AgentManager**: Zarządzanie cyklem życia Azure AI Agent
  - **ChatManager**: Zarządzanie sesjami czatu i wątkami
  - **VoiceAssistant**: Integracja z Azure OpenAI Realtime API dla głosu i awatara

- **Endpointy API**:
  ```
  GET  /                      - Główna strona (avatar + chat)
  GET  /chat                  - Interfejs czatu
  GET  /avatar                - Interfejs głosowy z awatarem
  GET  /health                - Health check
  POST /chat/stream           - Streaming czatu
  DELETE /chat/clear          - Czyszczenie sesji
  GET  /agent/rls-users       - Lista użytkowników RLS
  WS   /ws/voice              - WebSocket dla asystenta głosowego
  POST /avatar/session        - Tworzenie sesji WebRTC avatar
  ```

### 3. Azure AI Services

#### Azure AI Foundry Agent Service
- **Projekt AI**: prj-{prefix}-{suffix}
- **Modele**:
  - `gpt-4o-mini` (2024-07-18): Model główny dla agenta
  - `text-embedding-3-small`: Embeddingi do semantic search
- **Funkcje**:
  - Orkiestracja agentów AI
  - Integracja z narzędziami (Tools)
  - Code Interpreter
  - MCP Tool integration

#### Azure OpenAI Realtime API
- **Voice/Avatar Services**:
  - Generowanie mowy (TTS)
  - Rozpoznawanie mowy (STR)
  - WebRTC streaming dla awatara
  - Domyślny głos: en-US-AvaNeural

#### Application Insights
- **Monitoring**:
  - OpenTelemetry tracing
  - Distributed tracing z agentami
  - Instrumentacja HTTP requests
  - Logi aplikacji

### 4. Model Context Protocol (MCP)

MCP Server zapewnia standardowy interfejs do narzędzi bazodanowych:

- **mcp_server_sales_analysis.py**:
  - `get_multiple_table_schemas`: Pobiera schematy tabel z bazy
  - `execute_sales_query`: Wykonuje zapytania SQL do analizy sprzedaży
  - `get_current_utc_date`: Zwraca aktualną datę UTC
  - `semantic_search_products`: Wyszukiwanie semantyczne produktów z pgvector

- **Konfiguracja**:
  - Label: "ZavaSalesAnalysisMcpServer"
  - Approval mode: "never" (brak human-in-the-loop)
  - Transport: HTTP/HTTPS (dev tunnel w development)

### 5. Warstwa Danych - PostgreSQL

#### PostgreSQL 17 z pgvector
- **Container**: pgvector/pgvector:pg17
- **Port**: 5432
- **Baza**: postgres
- **Features**:
  - **pgvector extension**: Semantic search na embeddingach
  - **Row Level Security (RLS)**: Bezpieczeństwo na poziomie wierszy
  
#### Row Level Security (RLS)
Zabezpieczenie danych na podstawie ról użytkowników:
```
Centrala (00000000-0000-0000-0000-000000000000) - dostęp do wszystkich danych
Tauron Warszawa (f47ac10b-58cc-4372-a567-0e02b2c3d479)
Tauron Kraków (6ba7b810-9dad-11d1-80b4-00c04fd430c8)
Tauron Wrocław (a1b2c3d4-e5f6-7890-abcd-ef1234567890)
Tauron Poznań (d8e9f0a1-b2c3-4567-8901-234567890abc)
Tauron Gdańsk (3b9ac9fa-cd5e-4b92-a7f2-b8c1d0e9f2a3)
Tauron Katowice (e7f8a9b0-c1d2-3e4f-5678-90abcdef1234)
Tauron Łódź (9c8b7a65-4321-fed0-9876-543210fedcba)
Tauron Online (2f4e6d8c-1a3b-5c7e-9f0a-b2d4f6e8c0a2)
```

#### Dane w bazie:
- **Products**: Produkty energetyczne z embeddingami
- **Sales**: Dane sprzedaży z RLS
- **Stores**: Lokalizacje sklepów Tauron
- **Reference Data**: Dane referencyjne dla analizy

### 6. Infrastructure as Code (Bicep)

Pełna automatyzacja infrastruktury Azure:

- **main.bicep**: Główny template
  - Resource Group
  - Deployment orchestration
  
- **foundry.bicep**: Azure AI Foundry account
  
- **foundry-project.bicep**: AI Project configuration
  
- **foundry-model-deployment.bicep**: Deployment modeli AI
  - GPT-4o-mini
  - text-embedding-3-small
  
- **application-insights.bicep**: Monitoring infrastructure

**Deployment**:
```bash
./infra/deploy.sh       # Linux/Mac
./infra/deploy.ps1      # Windows
```

### 7. Data Generation Pipeline

Generowanie i przygotowanie danych:

- **generate_zava_postgres.py**: Generowanie danych sprzedaży dla PostgreSQL
- **add_description_embeddings.py**: Dodawanie embeddingów dla opisów produktów
- **add_image_embeddings.py**: Dodawanie embeddingów dla obrazów
- **RAFT Generator**: 
  - Generowanie dokumentów RAG (Retrieval Augmented Generation)
  - Knowledge base dla produktów
  - Dokumentacja bezpieczeństwa produktów

## Przepływ Danych

### Scenariusz 1: Chat Tekstowy
1. Użytkownik wysyła wiadomość przez Web UI
2. FastAPI otrzymuje request na `/chat/stream`
3. AgentManager inicjalizuje Azure AI Agent
4. Agent analizuje zapytanie i wybiera narzędzia
5. MCP Server wykonuje zapytanie do PostgreSQL z RLS
6. PostgreSQL zwraca dane (tylko dostępne dla użytkownika)
7. Agent formatuje odpowiedź
8. Streaming response do klienta przez SSE (Server-Sent Events)

### Scenariusz 2: Voice Assistant
1. Użytkownik mówi do interfejsu awatara
2. WebSocket `/ws/voice` przekazuje audio do Azure Realtime API
3. Azure STR konwertuje mowę na tekst
4. Agent przetwarza zapytanie i używa MCP tools
5. Odpowiedź jest generowana tekstowo
6. Azure TTS konwertuje tekst na mowę
7. Audio + animacja awatara wysyłane przez WebRTC
8. Wizualizacje/wykresy wyświetlane w oknie czatu

### Scenariusz 3: Semantic Search
1. Użytkownik pyta o produkt (np. "produkty do montażu paneli")
2. Agent wywołuje `semantic_search_products` przez MCP
3. MCP Server generuje embedding z text-embedding-3-small
4. PostgreSQL wykonuje podobieństwo wektorowe z pgvector
5. Zwraca najbardziej podobne produkty
6. Agent prezentuje wyniki użytkownikowi

## Bezpieczeństwo

### Row Level Security (RLS)
- Każde zapytanie zawiera `rls_user_id`
- PostgreSQL automatycznie filtruje dane na podstawie polityk RLS
- Użytkownicy widzą tylko dane swojej lokalizacji
- Centrala ma dostęp do wszystkich danych

### Azure AI Security
- Azure Entra ID authentication
- Credential-based access do Azure services
- Application Insights dla audytu
- Managed identities w produkcji

### API Security
- CORS configuration
- Health checks
- Session management
- WebSocket authentication

## Monitoring i Observability

### Application Insights
- **Distributed Tracing**:Śledzenie requestów przez cały stack
- **Custom Events**: Tracking operacji agenta
- **Performance Metrics**: Latency, throughput
- **Error Tracking**: Exception logging i alerting

### Logging
- FastAPI access logs
- Agent operation logs
- Database query logs
- MCP server logs

## Deployment

### Local Development
```bash
# 1. Uruchom PostgreSQL
docker-compose up -d

# 2. Inicjalizuj bazę
./scripts/init-db.sh

# 3. Zainstaluj zależności
pip install -r requirements.lock.txt

# 4. Skonfiguruj zmienne środowiskowe
# Ustaw Azure credentials i endpoints

# 5. Uruchom MCP Server
cd src/python/mcp_server
python mcp_server_sales_analysis.py

# 6. Uruchom aplikację
cd src/python/workshop
python app.py
```

### Azure Deployment
```bash
# 1. Deploy infrastructure
cd infra
./deploy.sh

# 2. Zapisz output variables
# 3. Skonfiguruj App Service lub Container Apps
# 4. Deploy aplikacji
```

## Technologie i Narzędzia

### Backend
- **Python 3.11+**
- **FastAPI**: Web framework
- **Azure SDK**: AI Foundry, OpenAI
- **PostgreSQL Driver**: psycopg2
- **OpenTelemetry**: Tracing

### Frontend
- **HTML5/CSS3/JavaScript**
- **WebRTC**: Avatar streaming
- **Server-Sent Events**: Chat streaming
- **WebSocket**: Voice communication

### Infrastructure
- **Azure Bicep**: IaC
- **Docker Compose**: Local development
- **Azure AI Foundry**: AI orchestration
- **PostgreSQL 17**: Database with pgvector

### AI/ML
- **GPT-4o-mini**: Główny model LLM
- **text-embedding-3-small**: Embeddings
- **Azure OpenAI Realtime API**: Voice/Avatar
- **pgvector**: Vector similarity search

## Metryki i KPIs

- **Latency**: Czas odpowiedzi agenta (< 2s target)
- **Availability**: Uptime aplikacji (99.9% target)
- **Query Performance**: Czas wykonania SQL (< 500ms target)
- **User Sessions**: Liczba aktywnych sesji
- **MCP Tool Calls**: Częstotliwość i sukces wywołań narzędzi

## Rozszerzalność

System jest zaprojektowany modularnie:
- ✅ Łatwe dodawanie nowych narzędzi MCP
- ✅ Możliwość zmiany modeli AI
- ✅ Rozszerzanie RLS o nowe role
- ✅ Integracja z innymi źródłami danych
- ✅ Dodawanie nowych interfejsów użytkownika

## Źródła i Dokumentacja

- **Workshop Documentation**: https://microsoft.github.io/aitour26-WRK540-unlock-your-agents-potential-with-model-context-protocol/
- **Azure AI Foundry**: https://learn.microsoft.com/azure/ai-foundry/
- **Model Context Protocol**: https://learn.microsoft.com/azure/developer/azure-mcp-server/
- **PostgreSQL pgvector**: https://learn.microsoft.com/azure/postgresql/flexible-server/how-to-use-pgvector
- **Row Level Security**: https://learn.microsoft.com/azure/postgresql/flexible-server/security-access-control#row-level-security

---

*Dokument wygenerowany: 31 października 2025*
*Projekt: Microsoft AI Tour 2026 - WRK540*
