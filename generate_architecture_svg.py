"""
Generator diagramu w formacie SVG - kompatybilny z Visio
SVG można importować do Microsoft Visio
"""

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle

# Konfiguracja
plt.figure(figsize=(14, 8))
ax = plt.gca()
ax.set_xlim(0, 14)
ax.set_ylim(0, 8)
ax.axis('off')

# Kolory
colors = {
    'user': '#FFB900',
    'app': '#68217A', 
    'database': '#336791',
    'azure': '#0078D4',
}

def draw_box(x, y, width, height, text, color, textcolor='white', fontsize=14):
    """Rysuje prosty prostokąt"""
    box = FancyBboxPatch(
        (x, y), width, height,
        boxstyle="round,pad=0.2",
        edgecolor='black',
        facecolor=color,
        linewidth=4
    )
    ax.add_patch(box)
    ax.text(x + width/2, y + height/2, text,
            ha='center', va='center',
            fontsize=fontsize, fontweight='bold',
            color=textcolor)

def draw_arrow(x1, y1, x2, y2, label=''):
    """Rysuje grubą strzałkę"""
    arrow = FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle='->', mutation_scale=30,
        linewidth=4,
        color='black'
    )
    ax.add_patch(arrow)
    if label:
        mid_x = (x1 + x2) / 2
        mid_y = (y1 + y2) / 2
        ax.text(mid_x, mid_y + 0.3, label,
                ha='center', va='bottom',
                fontsize=11, fontweight='bold',
                bbox={'boxstyle': 'round,pad=0.4', 'facecolor': 'yellow', 'edgecolor': 'black', 'linewidth': 2})

# Tytuł
ax.text(7, 7.5, 'Architektura Zava Agent',
        ha='center', va='center',
        fontsize=18, fontweight='bold')

ax.text(7, 7, 'Agent AI + Avatar Głosowy + MCP Server + PostgreSQL',
        ha='center', va='center',
        fontsize=11, color='gray')

# Azure Cloud (tło)
cloud = Rectangle((0.5, 2), 13, 3.8, 
                  linewidth=4, edgecolor=colors['azure'], 
                  facecolor='white', linestyle='--', alpha=0.3)
ax.add_patch(cloud)
ax.text(7, 5.6, 'Microsoft Azure Container Apps', 
        ha='center', fontsize=11, fontweight='bold', color=colors['azure'])

# 4 główne komponenty
draw_box(1, 4.5, 2.8, 1.2, 'Użytkownik\nChat', colors['user'], 'black', 14)
draw_box(1, 2.8, 2.8, 1.2, 'Avatar\nGłos', colors['user'], 'black', 14)
draw_box(4.5, 3.5, 2.8, 1.5, 'AI Agent\nGPT-4o-mini', colors['app'], 'white', 15)
draw_box(8, 4.5, 2.5, 1.2, 'MCP Server\nNarzędzia', '#FF6B6B', 'white', 13)
draw_box(8, 2.8, 2.5, 1.2, 'PostgreSQL\n+ RLS', colors['database'], 'white', 13)

# Strzałki z opisami
draw_arrow(3.8, 5.1, 4.5, 4.8, 'Pytanie')
draw_arrow(3.8, 3.4, 4.5, 3.8, 'Głos')
draw_arrow(7.3, 4.8, 8, 5.1, 'Wywołanie')
draw_arrow(10.5, 5.1, 10.5, 4.0, 'Query SQL')
draw_arrow(9.75, 4.0, 9.75, 5.1, 'Wyniki')
draw_arrow(8, 4.3, 7.3, 4.3, 'Dane')
draw_arrow(4.5, 3.5, 3.8, 3.8, 'Odpowiedź')

# MCP opis
ax.text(9.25, 4.35, 'MCP', ha='center', fontsize=9, 
        bbox={'boxstyle': 'round,pad=0.2', 'facecolor': 'yellow', 'edgecolor': 'black', 'linewidth': 1},
        color='black', fontweight='bold')

# Przepływ - duże liczby
step_y = 1.3
ax.text(7, step_y + 0.3, 'Jak to działa?', ha='center', fontsize=14, fontweight='bold')

steps = [
    '1. Użytkownik pyta (chat) lub mówi (avatar)',
    '2. AI Agent rozumie i wywołuje MCP Server',
    '3. MCP Server wykonuje zapytanie do PostgreSQL (RLS)',
    '4. Agent odpowiada tekstem lub głosem'
]

for i, step in enumerate(steps):
    y = step_y - 0.15 - (i * 0.22)
    ax.text(0.8, y, step, ha='left', fontsize=10, fontweight='bold')

# Kluczowe cechy - po prawej
features_x = 10
features_y = 1.3
ax.text(features_x, features_y + 0.3, 'Korzyści:', ha='left', fontsize=14, fontweight='bold')

features = [
    '✓ Chat + Avatar głosowy',
    '✓ Bezpieczne dane (RLS)',
    '✓ MCP Server (standard)',
    '✓ Wszystko w Azure',
]

for i, feature in enumerate(features):
    y = features_y - 0.15 - (i * 0.22)
    ax.text(features_x, y, feature, ha='left', fontsize=10, fontweight='bold')

# Stopka
ax.text(7, 0.15, 'Microsoft AI Tour 2026 - Chat + Avatar + MCP Server + PostgreSQL',
        ha='center', va='center', fontsize=9, color='gray', style='italic')

# Zapisz w różnych formatach
plt.tight_layout()

# SVG - można importować do Visio
plt.savefig('/workspace/architecture-minimal.svg', format='svg', bbox_inches='tight', facecolor='white')
print("✅ Diagram zapisany w formacie SVG (kompatybilny z Visio):")
print("   - architecture-minimal.svg")

# PDF - wysoka jakość, można otworzyć w Visio
plt.savefig('/workspace/architecture-minimal.pdf', format='pdf', bbox_inches='tight', facecolor='white')
print("   - architecture-minimal.pdf")

# EMF byłoby idealne dla Visio, ale matplotlib nie obsługuje bezpośrednio
print("\n💡 Jak zaimportować do Visio:")
print("   1. Otwórz Visio")
print("   2. Insert > Picture > From File")
print("   3. Wybierz architecture-minimal.svg lub .pdf")
print("   4. Diagram zostanie zaimportowany jako edytowalny obiekt")

plt.close()
