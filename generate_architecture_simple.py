"""
Generator uproszczonego diagramu architektury dla biznesu
Pokazuje kluczowe komponenty: Agent, MCP, PostgreSQL w Azure Container Apps
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle

# Konfiguracja
plt.figure(figsize=(16, 10))
ax = plt.gca()
ax.set_xlim(0, 16)
ax.set_ylim(0, 10)
ax.axis('off')

# Definicje kolorów - uproszczona paleta
colors = {
    'azure': '#0078D4',      # Niebieski Azure
    'user': '#FFB900',       # Żółty dla użytkownika
    'agent': '#68217A',      # Fioletowy dla agenta
    'mcp': '#FF6B6B',        # Czerwony dla MCP
    'database': '#336791',   # Niebieski dla bazy
}

def draw_box(x, y, width, height, text, color, textcolor='white', fontsize=11, bold=True):
    """Rysuje kolorowy prostokąt z tekstem"""
    box = FancyBboxPatch(
        (x, y), width, height,
        boxstyle="round,pad=0.15",
        edgecolor='black',
        facecolor=color,
        linewidth=3
    )
    ax.add_patch(box)
    weight = 'bold' if bold else 'normal'
    ax.text(x + width/2, y + height/2, text,
            ha='center', va='center',
            fontsize=fontsize, fontweight=weight,
            color=textcolor)

def draw_arrow(x1, y1, x2, y2, label='', style='solid', color='black'):
    """Rysuje strzałkę między dwoma punktami z etykietą"""
    arrow = FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle='->', mutation_scale=25,
        linestyle=style,
        linewidth=3,
        color=color
    )
    ax.add_patch(arrow)
    if label:
        mid_x = (x1 + x2) / 2
        mid_y = (y1 + y2) / 2
        ax.text(mid_x, mid_y + 0.2, label,
                ha='center', va='bottom',
                fontsize=9, fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.3', facecolor='white', edgecolor='gray'))

def draw_cloud(x, y, width, height, text):
    """Rysuje chmurę Azure"""
    # Tło chmury
    cloud = FancyBboxPatch(
        (x, y), width, height,
        boxstyle="round,pad=0.3",
        edgecolor=colors['azure'],
        facecolor='white',
        linewidth=4,
        linestyle='--',
        alpha=0.3
    )
    ax.add_patch(cloud)
    # Tekst
    ax.text(x + width/2, y + height - 0.4, text,
            ha='center', va='top',
            fontsize=14, fontweight='bold',
            color=colors['azure'])

# Tytuł główny
ax.text(8, 9.3, 'Architektura Rozwiązania Zava Agent',
        ha='center', va='center',
        fontsize=20, fontweight='bold')

ax.text(8, 8.8, 'Agent AI + Model Context Protocol + PostgreSQL w Azure Container Apps',
        ha='center', va='center',
        fontsize=12, style='italic', color='gray')

# AZURE CLOUD
draw_cloud(2, 1.5, 12, 6.5, 'Microsoft Azure - Container Apps')

# 1. UŻYTKOWNIK (na zewnątrz chmury)
draw_box(0.5, 4.5, 2, 1.2, '👤\nUżytkownik\nBiznesowy', colors['user'], 'black', 13)
ax.text(1.5, 4.3, '(Pracownik\nTauron)', ha='center', va='top', fontsize=8, style='italic')

# 2. WEB APP - Interfejs
draw_box(3.5, 6.5, 2.5, 1, 'Web App\n💬 Chat + 🎤 Głos', colors['agent'], 'white', 12)

# 3. AI AGENT - Główny komponent
draw_box(3, 4, 3.5, 1.8, 'AI Agent\n(Azure AI Foundry)', colors['agent'], 'white', 13)
ax.text(4.75, 5.2, 'GPT-4o-mini', ha='center', fontsize=9, color='white', style='italic')
ax.text(4.75, 4.9, 'Rozmowa z użytkownikiem', ha='center', fontsize=8, color='white')
ax.text(4.75, 4.6, 'Analiza zapytań', ha='center', fontsize=8, color='white')
ax.text(4.75, 4.3, 'Odpowiedzi biznesowe', ha='center', fontsize=8, color='white')

# 4. MCP SERVER - Łącznik z bazą
draw_box(7.5, 4, 3.5, 1.8, 'MCP Server\n(Model Context Protocol)', colors['mcp'], 'white', 12)
ax.text(9.25, 5.2, 'Standardowy protokół', ha='center', fontsize=8, color='white', style='italic')
ax.text(9.25, 4.9, '📊 Odpytywanie bazy', ha='center', fontsize=9, color='white')
ax.text(9.25, 4.6, '🔍 Semantic search', ha='center', fontsize=9, color='white')
ax.text(9.25, 4.3, '📈 Analiza sprzedaży', ha='center', fontsize=9, color='white')

# 5. POSTGRESQL - Baza danych
draw_box(12, 4, 3, 1.8, 'PostgreSQL 17\n+ pgvector', colors['database'], 'white', 13)
ax.text(13.5, 5.2, '🔒 Row Level Security', ha='center', fontsize=9, color='white')
ax.text(13.5, 4.9, '8 lokalizacji Tauron', ha='center', fontsize=8, color='white')
ax.text(13.5, 4.6, 'Produkty energetyczne', ha='center', fontsize=8, color='white')
ax.text(13.5, 4.3, 'Dane sprzedaży', ha='center', fontsize=8, color='white')

# 6. MONITORING
draw_box(10, 6.5, 3.5, 1, 'Application Insights\n📊 Monitoring', colors['azure'], 'white', 11)

# STRZAŁKI - Przepływ danych z opisami
# 1. Użytkownik -> Web App
draw_arrow(2.5, 5.1, 3.5, 6.8, 'Pytanie\nużytkownika', 'solid', 'black')

# 2. Web App -> AI Agent
draw_arrow(4.75, 6.5, 4.75, 5.8, 'Request', 'solid', 'black')

# 3. AI Agent -> MCP
draw_arrow(6.5, 4.9, 7.5, 4.9, 'Zapytanie\no dane', 'solid', colors['mcp'])

# 4. MCP -> PostgreSQL
draw_arrow(11, 4.9, 12, 4.9, 'SQL Query\n+ RLS', 'solid', colors['database'])

# 5. PostgreSQL -> MCP (odpowiedź)
draw_arrow(12, 4.6, 11, 4.6, 'Wyniki', 'dashed', colors['database'])

# 6. MCP -> AI Agent (odpowiedź)
draw_arrow(7.5, 4.6, 6.5, 4.6, 'Dane', 'dashed', colors['mcp'])

# 7. AI Agent -> Web App (odpowiedź)
draw_arrow(5.5, 5.8, 5.5, 6.5, 'Odpowiedź', 'dashed', 'black')

# 8. Web App -> Użytkownik (odpowiedź)
draw_arrow(3.5, 7, 2.5, 5.4, 'Wynik\nw czacie', 'dashed', 'black')

# 9. Monitoring connections
draw_arrow(6, 6.5, 10, 6.8, '', 'dotted', 'gray')
draw_arrow(9, 5.8, 11, 6.5, '', 'dotted', 'gray')

# PRZEPŁYW DANYCH - Numeracja kroków
steps_x = 0.5
steps_y = 2.5
ax.text(steps_x + 1, steps_y + 0.8, '📋 Przepływ Danych',
        ha='center', fontsize=13, fontweight='bold',
        bbox=dict(boxstyle='round,pad=0.5', facecolor='lightyellow', edgecolor='black', linewidth=2))

steps = [
    '1️⃣ Użytkownik zadaje pytanie (chat/głos)',
    '2️⃣ AI Agent analizuje intencję',
    '3️⃣ Agent wywołuje MCP Server',
    '4️⃣ MCP odpytuje PostgreSQL (z RLS)',
    '5️⃣ Baza zwraca tylko dozwolone dane',
    '6️⃣ MCP formatuje wynik',
    '7️⃣ Agent generuje odpowiedź',
    '8️⃣ Użytkownik otrzymuje wynik',
]

for i, step in enumerate(steps):
    y_pos = steps_y + 0.4 - (i * 0.22)
    ax.text(steps_x, y_pos, step,
            ha='left', va='center', fontsize=9)

# PRZYKŁAD UŻYCIA
example_x = 3
example_y = 2.5
ax.text(example_x + 2.5, example_y + 0.8, '💡 Przykład Użycia',
        ha='center', fontsize=13, fontweight='bold',
        bbox=dict(boxstyle='round,pad=0.5', facecolor='lightblue', edgecolor='black', linewidth=2))

ax.text(example_x, example_y + 0.35, '❓ Pytanie:', ha='left', fontsize=10, fontweight='bold')
ax.text(example_x + 0.1, example_y + 0.1, '"Ile sprzedaliśmy w Warszawie w tym miesiącu?"',
        ha='left', fontsize=9, style='italic')

ax.text(example_x, example_y - 0.2, '🤖 Agent:', ha='left', fontsize=10, fontweight='bold')
ax.text(example_x + 0.1, example_y - 0.45, '→ Rozumie pytanie o sprzedaż',
        ha='left', fontsize=8)
ax.text(example_x + 0.1, example_y - 0.65, '→ Wywołuje MCP z parametrami',
        ha='left', fontsize=8)

ax.text(example_x, example_y - 0.95, '🔧 MCP Server:', ha='left', fontsize=10, fontweight='bold')
ax.text(example_x + 0.1, example_y - 1.2, '→ Generuje zapytanie SQL z RLS',
        ha='left', fontsize=8)
ax.text(example_x + 0.1, example_y - 1.4, '→ Pobiera dane tylko dla Warszawy',
        ha='left', fontsize=8)

ax.text(example_x, example_y - 1.7, '✅ Odpowiedź:', ha='left', fontsize=10, fontweight='bold')
ax.text(example_x + 0.1, example_y - 1.95, '"W październiku w Warszawie sprzedano 1,234 produktów',
        ha='left', fontsize=9, style='italic')
ax.text(example_x + 0.1, example_y - 2.15, 'na łączną kwotę 45,678 zł"',
        ha='left', fontsize=9, style='italic')

# KLUCZOWE TECHNOLOGIE
tech_x = 8.5
tech_y = 2.5
ax.text(tech_x + 2.25, tech_y + 0.8, '🔧 Technologie',
        ha='center', fontsize=13, fontweight='bold',
        bbox=dict(boxstyle='round,pad=0.5', facecolor='lightgreen', edgecolor='black', linewidth=2))

techs = [
    '☁️ Azure Container Apps',
    '🧠 Azure AI Foundry Agent',
    '💬 GPT-4o-mini (język naturalny)',
    '🔌 Model Context Protocol (standard)',
    '🐘 PostgreSQL 17 + pgvector',
    '🔒 Row Level Security (8 lokalizacji)',
    '📊 Application Insights (monitoring)',
    '🎤 Voice Assistant + Avatar',
]

for i, tech in enumerate(techs):
    y_pos = tech_y + 0.4 - (i * 0.22)
    ax.text(tech_x, y_pos, tech,
            ha='left', va='center', fontsize=9)

# KORZYŚCI BIZNESOWE
benefits_x = 12.5
benefits_y = 2.5
ax.text(benefits_x + 1.5, benefits_y + 0.8, '✨ Korzyści',
        ha='center', fontsize=13, fontweight='bold',
        bbox=dict(boxstyle='round,pad=0.5', facecolor='lightcoral', edgecolor='black', linewidth=2))

benefits = [
    '✓ Naturalna rozmowa (chat + głos)',
    '✓ Bezpieczny dostęp do danych',
    '✓ Każda lokalizacja widzi swoje dane',
    '✓ Szybkie odpowiedzi (< 2s)',
    '✓ Standardowy protokół MCP',
    '✓ Łatwe dodawanie nowych źródeł',
    '✓ Pełny monitoring w Azure',
    '✓ Skalowalność automatyczna',
]

for i, benefit in enumerate(benefits):
    y_pos = benefits_y + 0.4 - (i * 0.22)
    ax.text(benefits_x, y_pos, benefit,
            ha='left', va='center', fontsize=9)

# Stopka
ax.text(8, 0.3, 'Microsoft AI Tour 2026 - Uproszczona architektura dla biznesu',
        ha='center', va='center', fontsize=11, fontweight='bold', color='gray')

ax.text(8, 0.05, 'Wszystkie komponenty działają w Azure Container Apps - łatwy deployment i zarządzanie',
        ha='center', va='center', fontsize=9, style='italic', color='blue')

# Zapisz diagram
plt.tight_layout()
plt.savefig('/workspace/architecture-simple.png', dpi=300, bbox_inches='tight', facecolor='white')
plt.savefig('/workspace/architecture-simple-hires.png', dpi=600, bbox_inches='tight', facecolor='white')
print("✅ Uproszczony diagram architektury dla biznesu został wygenerowany:")
print("   - architecture-simple.png (300 DPI)")
print("   - architecture-simple-hires.png (600 DPI)")
plt.close()
