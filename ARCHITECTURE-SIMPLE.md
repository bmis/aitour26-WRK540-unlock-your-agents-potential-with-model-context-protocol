# Architektura Rozwiązania Zava Agent - Wersja dla Biznesu

## 🎯 Czym jest to rozwiązanie?

**Inteligentny asystent AI** dla pracowników Tauron, który pozwala rozmawiać z bazą danych jak z człowiekiem - przez chat lub głos.

---

## 📊 Główne Komponenty

```
┌─────────────────────────────────────────────────────────────────┐
│                    MICROSOFT AZURE                               │
│                   (Container Apps)                               │
│                                                                   │
│  ┌──────────┐     ┌──────────┐     ┌──────────┐                │
│  │   Web    │────▶│    AI    │────▶│   MCP    │────▶┌─────────┐│
│  │   App    │     │  Agent   │     │  Server  │     │PostgreSQL││
│  └──────────┘     └──────────┘     └──────────┘     └─────────┘│
│   Chat+Głos      GPT-4o-mini      Odpytywanie       Baza danych │
│                                       bazy                        │
└─────────────────────────────────────────────────────────────────┘
```

### 1️⃣ **Web App** - Interfejs dla użytkownika
- Chat tekstowy
- Asystent głosowy z awatarem
- Prosty w użyciu

### 2️⃣ **AI Agent** - Mózg systemu
- Rozumie pytania w języku naturalnym
- Używa GPT-4o-mini (Azure AI Foundry)
- Generuje odpowiedzi biznesowe

### 3️⃣ **MCP Server** - Łącznik z bazą danych
- Model Context Protocol (standard Microsoft)
- Tłumaczy pytania na zapytania SQL
- Wykonuje semantic search (wyszukiwanie inteligentne)

### 4️⃣ **PostgreSQL** - Baza danych
- Produkty energetyczne
- Dane sprzedaży
- **Row Level Security** - każda lokalizacja widzi tylko swoje dane

---

## 🔄 Jak to działa? (Krok po kroku)

```
1. Użytkownik: "Ile sprzedaliśmy w Warszawie w tym miesiącu?"
                     ↓
2. AI Agent rozumie intencję pytania
                     ↓
3. Agent wywołuje MCP Server z parametrami
                     ↓
4. MCP generuje zapytanie SQL z zabezpieczeniem RLS
                     ↓
5. PostgreSQL zwraca tylko dane dla Warszawy
                     ↓
6. MCP formatuje wynik
                     ↓
7. Agent generuje naturalną odpowiedź
                     ↓
8. Użytkownik: "W październiku w Warszawie sprzedano 1,234 produktów
                na łączną kwotę 45,678 zł"
```

---

## 💡 Przykład Rozmowy

**Użytkownik:** *"Pokaż mi najlepiej sprzedające się produkty w moim regionie"*

**AI Agent:**
- Rozpoznaje: zapytanie o produkty, lokalizację użytkownika
- Wywołuje MCP Server: `get_top_products(region='Warszawa', limit=10)`
- MCP odpytuje bazę z RLS (tylko dane Warszawy)
- Zwraca formatowany wynik

**Odpowiedź:** *"W Twoim regionie (Warszawa) najlepiej sprzedają się:*
1. *Panel fotowoltaiczny 400W - 234 szt.*
2. *Inwerter sieciowy 5kW - 156 szt.*
3. *Kabel solarny 6mm - 445m"*

---

## 🔒 Bezpieczeństwo - Row Level Security (RLS)

### Jak działa?

**Każdy użytkownik ma przypisaną lokalizację:**
- Warszawa widzi tylko dane z Warszawy
- Kraków widzi tylko dane z Krakowa
- Centrala widzi **wszystkie** dane

**Zabezpieczenie na poziomie bazy danych:**
- Nawet jeśli agent popełni błąd, baza nie zwróci niedozwolonych danych
- Automatyczne filtrowanie każdego zapytania
- Żadna ręczna konfiguracja nie jest potrzebna

### 8 Lokalizacji Tauron:
1. ✅ Tauron Warszawa
2. ✅ Tauron Kraków
3. ✅ Tauron Wrocław
4. ✅ Tauron Poznań
5. ✅ Tauron Gdańsk
6. ✅ Tauron Katowice
7. ✅ Tauron Łódź
8. ✅ Tauron Online
9. ⭐ **Centrala** (dostęp do wszystkich danych)

---

## 🚀 Kluczowe Technologie

| Technologia | Zastosowanie |
|------------|--------------|
| **Azure Container Apps** | Hosting całego rozwiązania w chmurze |
| **Azure AI Foundry Agent** | Orkiestracja agenta AI |
| **GPT-4o-mini** | Model językowy do rozmów |
| **Model Context Protocol** | Standardowy interfejs do narzędzi |
| **PostgreSQL 17** | Baza danych z pgvector |
| **Row Level Security** | Zabezpieczenie danych na poziomie wierszy |
| **Application Insights** | Monitoring i logi |
| **Voice + Avatar** | Asystent głosowy |

---

## ✨ Korzyści Biznesowe

### Dla Użytkowników:
✅ **Naturalna rozmowa** - pytaj jak chcesz, agent zrozumie  
✅ **Szybkie odpowiedzi** - wyniki w mniej niż 2 sekundy  
✅ **Dostęp głosowy** - możesz rozmawiać zamiast pisać  
✅ **Zawsze dostępny** - 24/7 bez przerw  

### Dla Biznesu:
✅ **Bezpieczeństwo danych** - RLS chroni dane na poziomie bazy  
✅ **Skalowalność** - automatyczne dopasowanie do ruchu  
✅ **Łatwa rozbudowa** - dodawanie nowych źródeł danych  
✅ **Pełny monitoring** - Application Insights śledzi wszystko  
✅ **Niskie koszty** - płacisz tylko za użycie  

### Dla IT:
✅ **Standardowy protokół** - MCP to standard Microsoft  
✅ **Łatwy deployment** - wszystko w Azure Container Apps  
✅ **Automatyczne skalowanie** - brak ręcznej konfiguracji  
✅ **Centralne logowanie** - jeden punkt monitoringu  

---

## 📈 Co Może Robić Agent?

### 1. Analiza Sprzedaży
- *"Pokaż sprzedaż z ostatniego miesiąca"*
- *"Który produkt sprzedaje się najlepiej?"*
- *"Porównaj sprzedaż z poprzednim kwartałem"*

### 2. Wyszukiwanie Produktów
- *"Jakie mamy produkty do montażu paneli?"*
- *"Pokaż wszystkie inwertery 5kW"*
- *"Produkty podobne do kabla solarnego"* (semantic search!)

### 3. Raporty i Wykresy
- *"Wygeneruj wykres sprzedaży"*
- *"Pokaż tabelę z top 10 produktów"*
- *"Przygotuj zestawienie za październik"*

### 4. Odpowiedzi na Pytania
- *"Ile mamy w magazynie?"*
- *"Kto kupił najwięcej w tym miesiącu?"*
- *"Jakie są wyniki mojego regionu?"*

---

## 🔧 Model Context Protocol (MCP) - Co To Jest?

**MCP to standardowy protokół od Microsoft** do łączenia agentów AI z zewnętrznymi narzędziami i danymi.

### Dlaczego MCP?
✅ **Standard branżowy** - nie zamknięta technologia  
✅ **Łatwa integracja** - działa z różnymi systemami  
✅ **Bezpieczny** - kontrola dostępu na poziomie protokołu  
✅ **Rozszerzalny** - łatwo dodać nowe narzędzia  

### Co Robi MCP w Tym Rozwiązaniu?
```
Agent AI ──[MCP]──▶ Narzędzia:
                    ├─ get_table_schemas      (pobierz strukturę tabel)
                    ├─ execute_sales_query    (wykonaj zapytanie SQL)
                    ├─ semantic_search        (wyszukiwanie inteligentne)
                    └─ get_current_date       (pobierz datę)
```

---

## 💾 Deployment - Jak to Wdrożyć?

### Krok 1: Infrastruktura Azure (automatyczna)
```bash
cd infra
./deploy.sh
```
To tworzy:
- Azure AI Foundry Project
- Container Apps environment
- PostgreSQL Database
- Application Insights
- Wszystkie potrzebne uprawnienia

### Krok 2: Deploy aplikacji
```bash
# Wszystko w Container Apps
az containerapp up --name zava-agent
```

### Krok 3: Gotowe! 🎉
Aplikacja działa na: `https://zava-agent.azurecontainerapps.io`

---

## 📊 Monitoring i Wsparcie

### Application Insights śledzi:
- 📈 Liczba zapytań użytkowników
- ⏱️ Czas odpowiedzi agenta
- ❌ Błędy i wyjątki
- 📊 Najpopularniejsze pytania
- 🔍 Ścieżki wykonania zapytań

### Alerty automatyczne:
- 🚨 Agent nie odpowiada > 5 sekund
- 🚨 Błędy połączenia z bazą
- 🚨 Przekroczenie limitów kosztów
- 🚨 Problemy z dostępnością

---

## 💰 Koszty

### Szacunkowe koszty miesięczne:

| Komponent | Koszt miesięczny (PLN) |
|-----------|------------------------|
| Azure AI Foundry (GPT-4o-mini) | ~200-500 zł |
| Container Apps (3 kontenery) | ~300-600 zł |
| PostgreSQL Flexible Server | ~400-800 zł |
| Application Insights | ~100-200 zł |
| **RAZEM** | **~1,000-2,100 zł/msc** |

*Koszty zależą od ruchu - przy małym użyciu może być mniej niż 1000 zł/msc*

---

## 🎯 Podsumowanie

### Co Otrzymujesz?
✅ Inteligentnego asystenta AI dla Tauron  
✅ Bezpieczny dostęp do danych (RLS)  
✅ Rozmowę głosową i tekstową  
✅ Automatyczną analizę i raporty  
✅ Pełny monitoring w Azure  
✅ Łatwą rozbudowę o nowe funkcje  

### Wszystko w Jednym Miejscu:
📦 **Azure Container Apps** - żadnych serwerów do zarządzania  
🔒 **Bezpieczeństwo** - dane chronione na każdym poziomie  
📊 **Monitoring** - wszystko pod kontrolą  
💡 **Prostota** - pytasz i dostajesz odpowiedź  

---

## 📞 Kontakt

**Projekt:** Microsoft AI Tour 2026 - WRK540  
**Tytuł:** Unlock Your Agents' Potential with Model Context Protocol and PostgreSQL  
**Dokumentacja:** https://microsoft.github.io/aitour26-WRK540-unlock-your-agents-potential-with-model-context-protocol/

---

*Ten dokument został stworzony dla osób biznesowych - skupia się na korzyściach i prostym wyjaśnieniu architektury.*
