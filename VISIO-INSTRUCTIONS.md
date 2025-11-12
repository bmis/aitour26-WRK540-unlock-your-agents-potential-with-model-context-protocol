# Jak Odtworzyć Diagram w Microsoft Visio

## 📋 Metoda 1: Import SVG/PDF (Najszybsza)

### Krok 1: Otwórz pliki
Wygenerowane pliki do importu:
- `architecture-minimal.svg` (najlepszy do Visio)
- `architecture-minimal.pdf` (alternatywa)

### Krok 2: Import do Visio
1. Otwórz **Microsoft Visio**
2. Utwórz nowy pusty diagram (Blank Drawing)
3. Kliknij **Insert** → **Pictures** → **From File**
4. Wybierz plik `architecture-minimal.svg`
5. Diagram zostanie zaimportowany jako obiekt wektorowy
6. Możesz rozgrupować (Ungroup) i edytować poszczególne elementy

---

## 🎨 Metoda 2: Ręczne Odtworzenie w Visio

Jeśli chcesz mieć pełną kontrolę i natywny diagram Visio:

### Przygotowanie:
1. Otwórz **Microsoft Visio**
2. Wybierz szablon: **Basic Diagram** lub **Cross-Functional Flowchart**
3. Rozmiar strony: **A4 poziomo** lub **Letter landscape**

### Krok 1: Narysuj komponenty (prostokąty)

#### Komponent 1: Użytkownik - Chat
- **Kształt:** Prostokąt z zaokrąglonymi rogami
- **Pozycja:** Lewa górna część
- **Rozmiar:** 6cm × 2.5cm
- **Kolor wypełnienia:** `#FFB900` (żółty)
- **Kolor tekstu:** Czarny
- **Tekst:** 
  ```
  Użytkownik
  Chat
  ```
- **Czcionka:** Arial Bold, 14pt

#### Komponent 2: Avatar - Głos
- **Kształt:** Prostokąt z zaokrąglonymi rogami
- **Pozycja:** Pod komponentem "Chat"
- **Rozmiar:** 6cm × 2.5cm
- **Kolor wypełnienia:** `#FFB900` (żółty)
- **Kolor tekstu:** Czarny
- **Tekst:** 
  ```
  Avatar
  Głos
  ```
- **Czcionka:** Arial Bold, 14pt

#### Komponent 3: AI Agent
- **Kształt:** Prostokąt z zaokrąglonymi rogami
- **Pozycja:** Środek (między użytkownikiem a MCP)
- **Rozmiar:** 6cm × 3cm
- **Kolor wypełnienia:** `#68217A` (fioletowy)
- **Kolor tekstu:** Biały
- **Tekst:** 
  ```
  AI Agent
  GPT-4o-mini
  ```
- **Czcionka:** Arial Bold, 15pt

#### Komponent 4: MCP Server
- **Kształt:** Prostokąt z zaokrąglonymi rogami
- **Pozycja:** Prawa górna część
- **Rozmiar:** 5.5cm × 2.5cm
- **Kolor wypełnienia:** `#FF6B6B` (czerwony)
- **Kolor tekstu:** Biały
- **Tekst:** 
  ```
  MCP Server
  Narzędzia
  ```
- **Czcionka:** Arial Bold, 13pt

#### Komponent 5: PostgreSQL
- **Kształt:** Prostokąt z zaokrąglonymi rogami
- **Pozycja:** Prawa dolna część (pod MCP Server)
- **Rozmiar:** 5.5cm × 2.5cm
- **Kolor wypełnienia:** `#336791` (niebieski)
- **Kolor tekstu:** Biały
- **Tekst:** 
  ```
  PostgreSQL
  + RLS
  ```
- **Czcionka:** Arial Bold, 13pt

### Krok 2: Dodaj tło Azure Cloud

#### Azure Container Apps (tło)
- **Kształt:** Duży prostokąt z zaokrąglonymi rogami
- **Pozycja:** Otacza komponenty 3, 4, 5 (Agent, MCP, PostgreSQL)
- **Rozmiar:** Dostosuj aby objąć 3 komponenty
- **Styl:** 
  - Obramowanie: `#0078D4` (niebieski Azure), linia przerywana, grubość 4pt
  - Wypełnienie: Białe, przezroczystość 70%
- **Tekst na górze:** "Microsoft Azure Container Apps"
- **Czcionka:** Arial Bold, 11pt, kolor `#0078D4`
- **Warstwa:** Wyślij na tył (Send to Back)

### Krok 3: Dodaj strzałki (connectors)

#### Strzałka 1: Chat → AI Agent
- **Typ:** Strzałka (Arrow connector)
- **Kierunek:** Od "Użytkownik Chat" do "AI Agent"
- **Grubość:** 3pt
- **Etykieta:** "Pytanie" (żółte tło, czarny tekst)

#### Strzałka 2: Avatar → AI Agent
- **Typ:** Strzałka (Arrow connector)
- **Kierunek:** Od "Avatar Głos" do "AI Agent"
- **Grubość:** 3pt
- **Etykieta:** "Głos" (żółte tło, czarny tekst)

#### Strzałka 3: AI Agent → MCP Server
- **Typ:** Strzałka (Arrow connector)
- **Kierunek:** Od "AI Agent" do "MCP Server"
- **Grubość:** 3pt
- **Etykieta:** "Wywołanie" (żółte tło, czarny tekst)

#### Strzałka 4: MCP Server → PostgreSQL
- **Typ:** Strzałka (Arrow connector)
- **Kierunek:** Od "MCP Server" do "PostgreSQL" (w dół)
- **Grubość:** 3pt
- **Etykieta:** "Query SQL" (żółte tło, czarny tekst)

#### Strzałka 5: PostgreSQL → MCP Server (powrót)
- **Typ:** Strzałka przerywana (Dashed arrow)
- **Kierunek:** Od "PostgreSQL" do "MCP Server" (w górę)
- **Grubość:** 3pt
- **Etykieta:** "Wyniki" (żółte tło, czarny tekst)

#### Strzałka 6: MCP Server → AI Agent (powrót)
- **Typ:** Strzałka przerywana (Dashed arrow)
- **Kierunek:** Od "MCP Server" do "AI Agent"
- **Grubość:** 3pt
- **Etykieta:** "Dane" (żółte tło, czarny tekst)

#### Strzałka 7: AI Agent → Użytkownik (powrót)
- **Typ:** Strzałka przerywana (Dashed arrow)
- **Kierunek:** Od "AI Agent" do "Użytkownik"
- **Grubość:** 3pt
- **Etykieta:** "Odpowiedź" (żółte tło, czarny tekst)

### Krok 4: Dodaj teksty i adnotacje

#### MCP Badge (pomiędzy komponentami)
- **Kształt:** Mały prostokąt zaokrąglony
- **Pozycja:** Pomiędzy AI Agent a MCP Server
- **Kolor:** Żółty
- **Tekst:** "MCP" (czarny, bold, 9pt)

#### Tytuł (na górze)
- **Tekst:** "Architektura Zava Agent"
- **Pozycja:** Górna część diagramu, wyśrodkowany
- **Czcionka:** Arial Black, 18pt

#### Podtytuł
- **Tekst:** "Agent AI + Avatar Głosowy + MCP Server + PostgreSQL"
- **Pozycja:** Pod tytułem
- **Czcionka:** Arial, 11pt, kursywa, szary

#### Przepływ danych (lewa strona, na dole)
- **Nagłówek:** "Jak to działa?" (Arial Bold, 14pt)
- **Lista:**
  ```
  1. Użytkownik pyta (chat) lub mówi (avatar)
  2. AI Agent rozumie i wywołuje MCP Server
  3. MCP Server wykonuje zapytanie do PostgreSQL (RLS)
  4. Agent odpowiada tekstem lub głosem
  ```
- **Czcionka:** Arial, 10pt, bold

#### Korzyści (prawa strona, na dole)
- **Nagłówek:** "Korzyści:" (Arial Bold, 14pt)
- **Lista:**
  ```
  ✓ Chat + Avatar głosowy
  ✓ Bezpieczne dane (RLS)
  ✓ MCP Server (standard)
  ✓ Wszystko w Azure
  ```
- **Czcionka:** Arial, 10pt, bold

#### Stopka (na dole)
- **Tekst:** "Microsoft AI Tour 2026 - Chat + Avatar + MCP Server + PostgreSQL"
- **Pozycja:** Dół diagramu, wyśrodkowany
- **Czcionka:** Arial, 9pt, kursywa, szary

---

## 🎨 Paleta Kolorów (Hex)

| Komponent | Kolor Hex | RGB |
|-----------|-----------|-----|
| Użytkownik/Avatar | `#FFB900` | RGB(255, 185, 0) |
| AI Agent | `#68217A` | RGB(104, 33, 122) |
| MCP Server | `#FF6B6B` | RGB(255, 107, 107) |
| PostgreSQL | `#336791` | RGB(51, 103, 145) |
| Azure (obramowanie) | `#0078D4` | RGB(0, 120, 212) |
| Żółte tło etykiet | `#FFEB3B` | RGB(255, 235, 59) |

**Jak ustawić kolor w Visio:**
1. Zaznacz kształt
2. Kliknij prawym → **Format Shape**
3. W sekcji **Fill** → **Solid Fill**
4. Kliknij **Color** → **More Colors**
5. Wybierz **Custom** → wpisz wartości RGB

---

## 💾 Zapisz Diagram

### Format Visio (.vsdx)
- **File** → **Save As**
- Wybierz format: **Visio Drawing (*.vsdx)**
- Nazwa: `Zava_Agent_Architecture.vsdx`

### Eksport do innych formatów z Visio:
- **PDF:** File → Export → Create PDF/XPS
- **PNG:** File → Export → Change File Type → PNG
- **SVG:** File → Export → Change File Type → SVG

---

## 📐 Układ Komponentów (Rozmieszczenie)

```
┌─────────────────────────────────────────────────────────────┐
│  Architektura Zava Agent                                    │
│  Agent AI + Avatar + MCP Server + PostgreSQL                │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────┐         ╔═══════════════════════════════╗    │
│  │Użytkownik│         ║  Azure Container Apps         ║    │
│  │  Chat    │────┐    ║                               ║    │
│  └──────────┘    │    ║  ┌─────────┐  ┌──────────┐   ║    │
│                  │    ║  │AI Agent │─▶│MCP Server│   ║    │
│  ┌──────────┐    ├───▶║  │GPT-4o   │◀─│Narzędzia │   ║    │
│  │  Avatar  │────┘    ║  └─────────┘  └─────┬────┘   ║    │
│  │  Głos    │         ║                     │        ║    │
│  └──────────┘         ║               ┌─────▼────┐   ║    │
│                        ║               │PostgreSQL│   ║    │
│                        ║               │  + RLS   │   ║    │
│                        ║               └──────────┘   ║    │
│                        ╚═══════════════════════════════╝    │
│                                                               │
│  Jak to działa?              Korzyści:                       │
│  1. User pyta/mówi          ✓ Chat + Avatar                 │
│  2. Agent → MCP             ✓ Bezpieczne (RLS)              │
│  3. MCP → PostgreSQL        ✓ MCP Standard                  │
│  4. Odpowiedź               ✓ Azure                         │
│                                                               │
│  Microsoft AI Tour 2026                                      │
└─────────────────────────────────────────────────────────────┘
```

---

## 🎯 Wskazówki dla Visio

1. **Używaj rastru (Grid):** View → Show → Grid (ułatwia wyrównanie)
2. **Snap to Grid:** View → Visual Aids → Snap to Grid
3. **Wyrównanie:** Zaznacz kilka kształtów → Shape → Align → Align Center
4. **Grupowanie:** Zaznacz wiele kształtów → Ctrl+G (łatwiejsze przenoszenie)
5. **Kopiowanie stylu:** Format Painter (skopiuj formatowanie między kształtami)
6. **Warstwy:** Użyj warstw (Layers) aby zarządzać tłem i pierwszym planem

---

## 📎 Gotowe Pliki

W folderze `/workspace` masz:
- `architecture-minimal.svg` - do importu do Visio
- `architecture-minimal.pdf` - alternatywny format
- `architecture-minimal.png` - podgląd

**Import SVG do Visio zapewnia najlepszą jakość!**

---

## 🆘 Troubleshooting

**Problem:** SVG nie importuje się poprawnie
- **Rozwiązanie:** Użyj pliku PDF zamiast SVG

**Problem:** Kolory są inne po imporcie
- **Rozwiązanie:** Rozgrupuj obiekt (Ungroup) i ręcznie popraw kolory

**Problem:** Tekst jest nieczytelny
- **Rozwiązanie:** Zwiększ rozmiar czcionki po imporcie

---

Masz teraz wszystko czego potrzebujesz do odtworzenia diagramu w Visio! 🎨
