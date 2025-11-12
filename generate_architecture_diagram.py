"""
Generator diagramu architektury dla projektu Zava Agent
Używa biblioteki matplotlib i networkx do wygenerowania wizualnego diagramu
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import matplotlib.lines as mlines

# Konfiguracja
plt.figure(figsize=(20, 14))
ax = plt.gca()
ax.set_xlim(0, 20)
ax.set_ylim(0, 14)
ax.axis('off')

# Definicje kolorów
colors = {
    'client': '#FFB900',
    'app': '#68217A',
    'azure': '#0078D4',
    'mcp': '#FF6B6B',
    'database': '#336791',
    'infra': '#107C10',
    'data': '#00BCF2'
}

def draw_box(x, y, width, height, text, color, textcolor='white', fontsize=10):
    """Rysuje kolorowy prostokąt z tekstem"""
    box = FancyBboxPatch(
        (x, y), width, height,
        boxstyle="round,pad=0.1",
        edgecolor='black',
        facecolor=color,
        linewidth=2
    )
    ax.add_patch(box)
    ax.text(x + width/2, y + height/2, text,
            ha='center', va='center',
            fontsize=fontsize, fontweight='bold',
            color=textcolor,
            wrap=True)

def draw_arrow(x1, y1, x2, y2, style='solid'):
    """Rysuje strzałkę między dwoma punktami"""
    arrow = FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle='->', mutation_scale=20,
        linestyle=style,
        linewidth=2,
        color='black'
    )
    ax.add_patch(arrow)

def draw_group(x, y, width, height, title, color='lightgray'):
    """Rysuje grupę (subgraph)"""
    group = FancyBboxPatch(
        (x, y), width, height,
        boxstyle="round,pad=0.15",
        edgecolor=color,
        facecolor='white',
        linewidth=3,
        alpha=0.3
    )
    ax.add_patch(group)
    ax.text(x + width/2, y + height - 0.3, title,
            ha='center', va='top',
            fontsize=12, fontweight='bold',
            color=color)

# Tytuł
ax.text(10, 13.5, 'Architektura Rozwiązania Zava Agent',
        ha='center', va='center',
        fontsize=18, fontweight='bold')

ax.text(10, 13, 'Azure AI Foundry + Model Context Protocol + PostgreSQL',
        ha='center', va='center',
        fontsize=12, style='italic', color='gray')

# 1. WARSTWA KLIENTA (górna lewa)
draw_group(0.5, 10.5, 3.5, 2, 'Warstwa Klienta', colors['client'])
draw_box(1, 11.7, 2.5, 0.5, 'Web Browser', colors['client'], 'black', 10)
draw_box(1, 11, 1.1, 0.5, 'Chat\nInterface', colors['client'], 'black', 8)
draw_box(2.4, 11, 1.1, 0.5, 'Voice\nAvatar', colors['client'], 'black', 8)

# 2. WARSTWA APLIKACJI (środek lewa)
draw_group(0.5, 6.5, 3.5, 3.5, 'Aplikacja FastAPI', colors['app'])
draw_box(1, 9.2, 2.5, 0.5, 'app.py\nFastAPI Server', colors['app'], 'white', 10)
draw_box(1, 8.5, 1.1, 0.4, 'REST API', colors['app'], 'white', 8)
draw_box(2.4, 8.5, 1.1, 0.4, 'WebSocket', colors['app'], 'white', 8)
draw_box(1, 7.8, 0.8, 0.4, 'Agent\nManager', colors['app'], 'white', 7)
draw_box(2, 7.8, 0.8, 0.4, 'Chat\nManager', colors['app'], 'white', 7)
draw_box(3, 7.8, 0.8, 0.4, 'Voice\nAssistant', colors['app'], 'white', 7)
draw_box(1.3, 7.1, 2, 0.4, 'Utilities & Config', colors['app'], 'white', 8)

# 3. AZURE AI SERVICES (górna środek)
draw_group(5, 10, 5.5, 2.5, 'Azure AI Services', colors['azure'])
draw_box(5.5, 11.7, 2, 0.5, 'Azure AI Foundry\nAgent Service', colors['azure'], 'white', 9)
draw_box(5.5, 11, 0.9, 0.4, 'GPT-4o\n-mini', colors['azure'], 'white', 7)
draw_box(6.6, 11, 0.9, 0.4, 'text-\nembedding', colors['azure'], 'white', 7)
draw_box(8, 11.7, 2, 0.5, 'Azure OpenAI\nRealtime API', colors['azure'], 'white', 9)
draw_box(5.5, 10.4, 4.5, 0.4, 'Application Insights\nMonitoring & Tracing', colors['azure'], 'white', 8)

# 4. MODEL CONTEXT PROTOCOL (środek środek)
draw_group(5, 6.5, 5.5, 3, 'Model Context Protocol', colors['mcp'])
draw_box(5.5, 8.7, 4.5, 0.5, 'MCP Server\nmcp_server_sales_analysis.py', colors['mcp'], 'white', 10)
draw_box(5.5, 7.9, 2.1, 0.5, 'get_multiple_\ntable_schemas', colors['mcp'], 'white', 7)
draw_box(7.9, 7.9, 2.1, 0.5, 'execute_\nsales_query', colors['mcp'], 'white', 7)
draw_box(5.5, 7.2, 2.1, 0.4, 'get_current_\nutc_date', colors['mcp'], 'white', 7)
draw_box(7.9, 7.2, 2.1, 0.4, 'semantic_search_\nproducts', colors['mcp'], 'white', 7)

# 5. WARSTWA DANYCH (dolny środek)
draw_group(5, 2.5, 5.5, 3.5, 'Warstwa Danych', colors['database'])
draw_box(6, 5.2, 3, 0.5, 'PostgreSQL 17 + pgvector', colors['database'], 'white', 10)
draw_box(5.5, 4.4, 2, 0.4, 'Row Level\nSecurity (RLS)', colors['database'], 'white', 8)
draw_box(7.8, 4.4, 2, 0.4, 'Semantic Search\npgvector', colors['database'], 'white', 8)
draw_box(5.5, 3.6, 1.3, 0.4, 'Product\nData', colors['database'], 'white', 7)
draw_box(7, 3.6, 1.3, 0.4, 'Sales\nData', colors['database'], 'white', 7)
draw_box(8.5, 3.6, 1.3, 0.4, 'Store\nLocations', colors['database'], 'white', 7)
draw_box(6, 2.9, 3, 0.4, '8 Lokalizacji Tauron + Centrala', colors['database'], 'white', 7)

# 6. INFRASTRUCTURE AS CODE (dolny prawy)
draw_group(11.5, 2.5, 4, 3.5, 'Infrastructure as Code', colors['infra'])
draw_box(12, 5.2, 3, 0.5, 'Azure Bicep Templates', colors['infra'], 'white', 10)
draw_box(12, 4.5, 1.3, 0.4, 'main.bicep', colors['infra'], 'white', 7)
draw_box(13.5, 4.5, 1.5, 0.4, 'foundry.bicep', colors['infra'], 'white', 7)
draw_box(12, 3.9, 1.8, 0.4, 'foundry-project\n.bicep', colors['infra'], 'white', 7)
draw_box(14, 3.9, 1, 0.4, 'model-\ndeploy', colors['infra'], 'white', 7)
draw_box(12, 3.2, 3, 0.4, 'application-insights.bicep', colors['infra'], 'white', 7)
draw_box(12.5, 2.8, 2, 0.3, 'Deploy: ./infra/deploy.sh', colors['infra'], 'white', 7)

# 7. DATA GENERATION (dolny lewy)
draw_group(0.5, 2.5, 3.5, 3.5, 'Data Generation', colors['data'])
draw_box(1, 5.2, 2.5, 0.5, 'Data Pipeline', colors['data'], 'white', 10)
draw_box(1, 4.4, 2.5, 0.4, 'generate_zava_\npostgres.py', colors['data'], 'white', 8)
draw_box(1, 3.8, 2.5, 0.4, 'add_embeddings.py\n(description + image)', colors['data'], 'white', 7)
draw_box(1, 3.2, 2.5, 0.4, 'RAFT Generator\nKnowledge Base', colors['data'], 'white', 8)
draw_box(1, 2.8, 2.5, 0.3, 'product_data.json', colors['data'], 'white', 7)

# 8. DEPLOYMENT & MONITORING (górny prawy)
draw_group(11.5, 10, 7.5, 2.5, 'Deployment & Operations', '#666666')
draw_box(12, 11.7, 3.2, 0.5, 'Docker Compose\nLocal Development', '#666666', 'white', 9)
draw_box(15.5, 11.7, 3.2, 0.5, 'Azure Container Apps\nProduction', '#666666', 'white', 9)
draw_box(12, 11, 1.5, 0.4, 'PostgreSQL\nContainer', '#666666', 'white', 7)
draw_box(13.7, 11, 1.5, 0.4, 'FastAPI\nApp', '#666666', 'white', 7)
draw_box(15.5, 11, 1.5, 0.4, 'MCP\nServer', '#666666', 'white', 7)
draw_box(17.2, 11, 1.6, 0.4, 'Health\nChecks', '#666666', 'white', 7)
draw_box(12, 10.4, 6.8, 0.4, 'OpenTelemetry Tracing & Distributed Logging', '#666666', 'white', 8)

# STRZAŁKI - Przepływ danych
# Klient -> Aplikacja
draw_arrow(2.25, 11, 2.25, 9.7)
draw_arrow(2.75, 11, 3.5, 9.7)

# Aplikacja -> Azure AI
draw_arrow(4, 8.5, 5.5, 11.9)
draw_arrow(3.8, 8.0, 5.5, 9.2)

# Aplikacja -> MCP
draw_arrow(4, 8.0, 5.5, 8.9)

# Azure AI -> MCP
draw_arrow(7.5, 11, 7.5, 9.2)

# MCP -> Database
draw_arrow(7.5, 7.9, 7.5, 5.7)
draw_arrow(9, 7.4, 8.5, 5.7)

# Data Pipeline -> Database
draw_arrow(4, 4.5, 5.5, 4.5)
draw_arrow(2.5, 3.5, 5.5, 3.8)

# IaC -> Azure AI (deployment)
draw_arrow(13.5, 5.7, 7.5, 10, 'dashed')
draw_arrow(13, 4.7, 6.5, 10.4, 'dashed')

# Voice Assistant -> Azure Realtime
draw_arrow(3.8, 8.2, 8, 11.7)

# Legenda
legend_x = 16.5
legend_y = 7.5
ax.text(legend_x + 1.2, legend_y + 1.2, 'Legenda Kolorów',
        ha='center', fontsize=12, fontweight='bold')

legend_items = [
    (colors['client'], 'Warstwa Klienta'),
    (colors['app'], 'Aplikacja FastAPI'),
    (colors['azure'], 'Azure AI Services'),
    (colors['mcp'], 'Model Context Protocol'),
    (colors['database'], 'Baza Danych PostgreSQL'),
    (colors['infra'], 'Infrastructure as Code'),
    (colors['data'], 'Generowanie Danych'),
]

for i, (color, label) in enumerate(legend_items):
    y_pos = legend_y + 0.8 - (i * 0.28)
    draw_box(legend_x, y_pos, 0.4, 0.2, '', color, 'white', 8)
    ax.text(legend_x + 0.5, y_pos + 0.1, label,
            ha='left', va='center', fontsize=9)

# Kluczowe funkcje
key_features_x = 16.5
key_features_y = 4.5
ax.text(key_features_x + 1.2, key_features_y + 1.2, 'Kluczowe Funkcje',
        ha='center', fontsize=12, fontweight='bold')

features = [
    '✓ Row Level Security (RLS)',
    '✓ Semantic Search (pgvector)',
    '✓ Voice Assistant + Avatar',
    '✓ Chat Streaming (SSE)',
    '✓ OpenTelemetry Tracing',
    '✓ MCP Standard Protocol',
    '✓ Code Interpreter',
    '✓ 8 Lokalizacji Tauron',
]

for i, feature in enumerate(features):
    y_pos = key_features_y + 0.9 - (i * 0.26)
    ax.text(key_features_x, y_pos, feature,
            ha='left', va='center', fontsize=8)

# Informacje techniczne
tech_x = 16.5
tech_y = 1.5
ax.text(tech_x + 1.2, tech_y + 0.8, 'Stack Technologiczny',
        ha='center', fontsize=12, fontweight='bold')

tech_stack = [
    'Python 3.11+ | FastAPI | Azure SDK',
    'PostgreSQL 17 | pgvector extension',
    'GPT-4o-mini | text-embedding-3-small',
    'Azure AI Foundry | Application Insights',
    'Docker Compose | Azure Bicep IaC',
]

for i, tech in enumerate(tech_stack):
    y_pos = tech_y + 0.5 - (i * 0.22)
    ax.text(tech_x, y_pos, tech,
            ha='left', va='center', fontsize=7, family='monospace')

# Stopka
ax.text(10, 0.3, 'Microsoft AI Tour 2026 - WRK540: Unlock Your Agents Potential with MCP and PostgreSQL',
        ha='center', va='center', fontsize=10, style='italic', color='gray')

ax.text(10, 0.05, 'Dokumentacja: https://microsoft.github.io/aitour26-WRK540-unlock-your-agents-potential-with-model-context-protocol/',
        ha='center', va='center', fontsize=8, color='blue')

# Zapisz diagram
plt.tight_layout()
plt.savefig('/workspace/architecture-diagram.png', dpi=300, bbox_inches='tight', facecolor='white')
plt.savefig('/workspace/architecture-diagram-hires.png', dpi=600, bbox_inches='tight', facecolor='white')
print("✅ Diagram architektury został wygenerowany:")
print("   - architecture-diagram.png (300 DPI)")
print("   - architecture-diagram-hires.png (600 DPI)")
plt.close()
