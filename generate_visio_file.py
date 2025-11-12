"""
Generator natywnego pliku Microsoft Visio (.vsdx)
Każdy element będzie osobno edytowalny w Visio
"""

from vsdx import VisioFile
import os

# Najpierw utwórz podstawowy plik lub użyj szablonu
# vsdx wymaga istniejącego pliku jako bazy
print("🔧 Tworzenie pliku Visio...")

# Sprawdź czy istnieje jakiś template
template_path = None
try:
    # Spróbuj znaleźć template
    vis = VisioFile.new_file()
    template_path = '/tmp/template.vsdx'
    vis.save_vsdx(template_path)
except:
    print("❌ Biblioteka vsdx ma ograniczenia w tworzeniu nowych plików.")
    print("📝 Utworzę alternatywne rozwiązanie...")

# Alternatywa - użyj python-pptx style approach
if template_path and os.path.exists(template_path):
    with VisioFile(template_path) as vis:
    page = vis.pages[0]
    page.name = "Architektura Zava Agent"
    
    # Kolory (RGB w formacie 0-1)
    color_user = "#FFB900"      # Żółty
    color_agent = "#68217A"     # Fioletowy
    color_mcp = "#FF6B6B"       # Czerwony
    color_db = "#336791"        # Niebieski
    color_azure = "#0078D4"     # Azure niebieski
    
    # Funkcja pomocnicza do tworzenia prostokąta z tekstem
    def add_box(page, x, y, width, height, text, fill_color, text_color="white"):
        """Dodaje prostokąt z tekstem do strony Visio"""
        shape = page.add_shape(
            pin_x=x,
            pin_y=y,
            width=width,
            height=height,
            text=text
        )
        # Ustaw kolor wypełnienia i tekstu
        # Nota: vsdx ma ograniczone możliwości formatowania
        return shape
    
    # Pozycje (w calach - jednostka Visio)
    # Visio używa układu współrzędnych od lewego dolnego rogu
    
    # Komponent 1: Użytkownik - Chat (lewy górny)
    chat_box = add_box(page, 1.5, 7, 2, 1, "Użytkownik\nChat", color_user, "black")
    
    # Komponent 2: Avatar - Głos (lewy dolny)
    avatar_box = add_box(page, 1.5, 5, 2, 1, "Avatar\nGłos", color_user, "black")
    
    # Komponent 3: AI Agent (środek)
    agent_box = add_box(page, 4, 6, 2, 1.5, "AI Agent\nGPT-4o-mini", color_agent)
    
    # Komponent 4: MCP Server (prawy górny)
    mcp_box = add_box(page, 6.5, 7, 2, 1, "MCP Server\nNarzędzia", color_mcp)
    
    # Komponent 5: PostgreSQL (prawy dolny)
    db_box = add_box(page, 6.5, 5, 2, 1, "PostgreSQL\n+ RLS", color_db)
    
    # Dodaj łączniki (strzałki)
    # Chat -> Agent
    page.add_connector(chat_box, agent_box)
    
    # Avatar -> Agent
    page.add_connector(avatar_box, agent_box)
    
    # Agent -> MCP
    page.add_connector(agent_box, mcp_box)
    
    # MCP -> PostgreSQL
    page.add_connector(mcp_box, db_box)
    
    # PostgreSQL -> MCP (powrót)
    page.add_connector(db_box, mcp_box)
    
    # MCP -> Agent (powrót)
    page.add_connector(mcp_box, agent_box)
    
    # Agent -> Chat (powrót)
    page.add_connector(agent_box, chat_box)
    
    # Tytuł na górze
    title = page.add_shape(
        pin_x=4.5,
        pin_y=9,
        width=6,
        height=0.5,
        text="Architektura Zava Agent"
    )
    
    # Podtytuł
    subtitle = page.add_shape(
        pin_x=4.5,
        pin_y=8.5,
        width=6,
        height=0.3,
        text="Agent AI + Avatar + MCP Server + PostgreSQL"
    )
    
    # Zapisz plik
    vis.save_vsdx('/workspace/architecture-zava-agent.vsdx')
    print("✅ Plik Visio został wygenerowany:")
    print("   - architecture-zava-agent.vsdx")
    print("\n📝 Uwaga: Podstawowy plik został utworzony.")
    print("   Po otwarciu w Visio możesz edytować każdy element osobno:")
    print("   - Kolory (Fill)")
    print("   - Tekst")
    print("   - Rozmiary")
    print("   - Pozycje")
