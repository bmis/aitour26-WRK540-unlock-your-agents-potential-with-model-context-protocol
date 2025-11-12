# Zava Agent - Szybki Przegląd

## Co to jest?

**Inteligentny asystent AI**, który pozwala rozmawiać z bazą danych jak z człowiekiem.

---

## Architektura (4 komponenty)

```
┌─────────────┐        ┌──────────┐        ┌────────────┐
│ Użytkownik  │───────▶│ AI Agent │───────▶│ MCP Server │
│ Chat/Avatar │◀───────│GPT-4o-mini│◀───────│  Narzędzia │
└─────────────┘        └──────────┘        └────────────┘
     Pytanie                                      │
     (tekst/głos)                                 ▼
                                           ┌────────────┐
                                           │ PostgreSQL │
                                           │   + RLS    │
                                           └────────────┘
                                           Bezpieczne dane
```

**Wszystko działa w:** Microsoft Azure Container Apps

---

## Jak to działa? (4 kroki)

1. **Użytkownik** pyta (chat tekstowy) lub mówi (avatar głosowy): "Ile sprzedaliśmy w Warszawie?"
2. **AI Agent** rozumie pytanie i wywołuje **MCP Server**
3. **MCP Server** wykonuje zapytanie do **PostgreSQL** (tylko dane dozwolone przez RLS)
4. **Odpowiedź** wraca do użytkownika tekstem lub głosem: "Sprzedano 1,234 produktów za 45,678 zł"

---

## Kluczowe Technologie

| Co? | Po co? |
|-----|--------|
| **Azure AI Foundry** | Agent AI |
| **GPT-4o-mini** | Rozmowy po polsku |
| **Avatar Głosowy** | Asystent z twarzą i głosem |
| **MCP Server** | Łącznik z bazą (standard Microsoft) |
| **PostgreSQL + RLS** | Bezpieczne dane |

**MCP Server** = Model Context Protocol - standardowy sposób łączenia AI z danymi i narzędziami

**RLS** = Row Level Security (każda lokalizacja widzi tylko swoje dane)

---

## Korzyści

✅ **Dwa tryby:** Chat tekstowy + Avatar głosowy  
✅ **Bezpieczne:** RLS chroni dane każdej lokalizacji  
✅ **Szybkie:** Odpowiedź w < 2 sekundy  
✅ **Standardowe:** MCP Server to protokół Microsoft  
✅ **Proste:** Wszystko w Azure Container Apps  

---

## Bezpieczeństwo (RLS)

**8 lokalizacji Tauron + Centrala:**
- Warszawa widzi tylko dane Warszawy
- Kraków widzi tylko dane Krakowa
- **Centrala** widzi wszystkie dane

**Zabezpieczenie w bazie danych** - nawet błąd agenta nie wyświetli cudzych danych.

---

## Przykład

**Pytanie (chat):** *"Pokaż top 3 produkty w moim regionie"*

**Lub pytanie (avatar głosowy):** 🎤 *"Pokaż mi najlepsze produkty"*

**AI Agent:**
1. Rozpoznaje intencję (produkty + region użytkownika)
2. Wywołuje **MCP Server**: `get_top_products(region='Kraków', limit=3)`
3. **MCP Server** odpytuje **PostgreSQL** (tylko dane Krakowa dzięki RLS)
4. Agent formatuje odpowiedź

**Odpowiedź (tekst lub głos):**  
*"Najlepiej sprzedające się produkty w Krakowie:*
1. *Panel 400W - 189 szt.*
2. *Inwerter 5kW - 134 szt.*
3. *Kabel 6mm - 378m"*

---

## Koszt

**~1,000-2,100 zł/miesiąc** (zależne od użycia)

Mały ruch = bliżej 1,000 zł  
Duży ruch = bliżej 2,100 zł

---

## Deployment

```bash
# Krok 1: Deploy infrastruktury
cd infra && ./deploy.sh

# Krok 2: Gotowe!
# Aplikacja działa automatycznie
```

---

## Kontakt

**Microsoft AI Tour 2026 - WRK540**  
*Unlock Your Agents' Potential with Model Context Protocol and PostgreSQL*

---

**To wszystko!** Agent AI + Avatar + MCP Server + PostgreSQL = Bezpieczny i inteligentny asystent dla Tauron 🎯

**4 komponenty:**
1. 💬 Chat + 🎤 Avatar (użytkownik)
2. 🤖 AI Agent (GPT-4o-mini)
3. 🔌 MCP Server (łącznik)
4. 🐘 PostgreSQL + RLS (baza)
