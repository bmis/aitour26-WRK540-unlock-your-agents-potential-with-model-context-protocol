"""
Generator diagramu w formacie Draw.io (.drawio / .xml)
Draw.io może eksportować do formatu .vsdx (Visio)
Każdy element jest w pełni edytowalny
"""

import xml.etree.ElementTree as ET
from xml.dom import minidom

def create_drawio_diagram():
    """Tworzy diagram w formacie Draw.io XML"""
    
    # Root element
    mxfile = ET.Element('mxfile', {
        'host': 'app.diagrams.net',
        'modified': '2025-10-31T12:00:00.000Z',
        'agent': 'Python Generator',
        'version': '21.1.0',
        'type': 'device'
    })
    
    diagram = ET.SubElement(mxfile, 'diagram', {
        'name': 'Architektura Zava Agent',
        'id': 'zava-architecture'
    })
    
    mxGraphModel = ET.SubElement(diagram, 'mxGraphModel', {
        'dx': '1434',
        'dy': '780',
        'grid': '1',
        'gridSize': '10',
        'guides': '1',
        'tooltips': '1',
        'connect': '1',
        'arrows': '1',
        'fold': '1',
        'page': '1',
        'pageScale': '1',
        'pageWidth': '1200',
        'pageHeight': '800',
        'math': '0',
        'shadow': '0'
    })
    
    root = ET.SubElement(mxGraphModel, 'root')
    
    # Cells (wymagane przez Draw.io)
    ET.SubElement(root, 'mxCell', {'id': '0'})
    ET.SubElement(root, 'mxCell', {'id': '1', 'parent': '0'})
    
    # Style definitions
    style_user = 'rounded=1;whiteSpace=wrap;html=1;fillColor=#FFB900;strokeColor=#000000;strokeWidth=3;fontStyle=1;fontSize=14;fontColor=#000000;'
    style_agent = 'rounded=1;whiteSpace=wrap;html=1;fillColor=#68217A;strokeColor=#000000;strokeWidth=3;fontStyle=1;fontSize=15;fontColor=#FFFFFF;'
    style_mcp = 'rounded=1;whiteSpace=wrap;html=1;fillColor=#FF6B6B;strokeColor=#000000;strokeWidth=3;fontStyle=1;fontSize=13;fontColor=#FFFFFF;'
    style_db = 'rounded=1;whiteSpace=wrap;html=1;fillColor=#336791;strokeColor=#000000;strokeWidth=3;fontStyle=1;fontSize=13;fontColor=#FFFFFF;'
    style_azure = 'rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#0078D4;strokeWidth=4;dashed=1;dashPattern=8 8;opacity=30;'
    style_arrow = 'endArrow=classic;html=1;strokeWidth=3;strokeColor=#000000;'
    style_arrow_dashed = 'endArrow=classic;html=1;strokeWidth=3;strokeColor=#000000;dashed=1;'
    style_title = 'text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;whiteSpace=wrap;rounded=0;fontSize=18;fontStyle=1;'
    style_subtitle = 'text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;whiteSpace=wrap;rounded=0;fontSize=11;fontStyle=2;fontColor=#666666;'
    style_text = 'text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;whiteSpace=wrap;rounded=0;fontSize=10;fontStyle=1;'
    style_label = 'edgeLabel;html=1;align=center;verticalAlign=middle;resizable=0;points=[];fontSize=11;fontStyle=1;labelBackgroundColor=#FFEB3B;'
    
    cell_id = 2
    
    def add_cell(parent, value, x, y, width, height, style, edge=False, source=None, target=None):
        """Dodaje komórkę (kształt lub krawędź) do diagramu"""
        nonlocal cell_id
        attrs = {
            'id': str(cell_id),
            'value': value,
            'style': style,
            'parent': parent,
            'vertex': '1' if not edge else '0'
        }
        
        if edge:
            attrs['edge'] = '1'
            if source:
                attrs['source'] = source
            if target:
                attrs['target'] = target
        
        cell = ET.SubElement(root, 'mxCell', attrs)
        
        if not edge:
            geometry = ET.SubElement(cell, 'mxGeometry', {
                'x': str(x),
                'y': str(y),
                'width': str(width),
                'height': str(height),
                'as': 'geometry'
            })
        else:
            geometry = ET.SubElement(cell, 'mxGeometry', {
                'relative': '1',
                'as': 'geometry'
            })
        
        cell_id += 1
        return str(cell_id - 1)
    
    # Tytuł
    add_cell('1', 'Architektura Zava Agent', 300, 20, 600, 40, style_title)
    
    # Podtytuł
    add_cell('1', 'Agent AI + Avatar Głosowy + MCP Server + PostgreSQL', 250, 60, 700, 30, style_subtitle)
    
    # Azure Cloud tło
    azure_id = add_cell('1', 'Microsoft Azure Container Apps', 350, 200, 700, 400, style_azure)
    
    # Komponenty
    chat_id = add_cell('1', 'Użytkownik\nChat', 100, 280, 180, 80, style_user)
    avatar_id = add_cell('1', 'Avatar\nGłos', 100, 420, 180, 80, style_user)
    agent_id = add_cell('1', 'AI Agent\nGPT-4o-mini', 400, 330, 200, 120, style_agent)
    mcp_id = add_cell('1', 'MCP Server\nNarzędzia', 700, 280, 180, 80, style_mcp)
    db_id = add_cell('1', 'PostgreSQL\n+ RLS', 700, 420, 180, 80, style_db)
    
    # Strzałki z etykietami
    # Chat -> Agent
    arrow1_id = add_cell('1', '', 0, 0, 0, 0, style_arrow, edge=True, source=chat_id, target=agent_id)
    add_cell(arrow1_id, 'Pytanie', 0, 0, 60, 20, style_label)
    
    # Avatar -> Agent
    arrow2_id = add_cell('1', '', 0, 0, 0, 0, style_arrow, edge=True, source=avatar_id, target=agent_id)
    add_cell(arrow2_id, 'Głos', 0, 0, 40, 20, style_label)
    
    # Agent -> MCP
    arrow3_id = add_cell('1', '', 0, 0, 0, 0, style_arrow, edge=True, source=agent_id, target=mcp_id)
    add_cell(arrow3_id, 'Wywołanie', 0, 0, 70, 20, style_label)
    
    # MCP -> PostgreSQL
    arrow4_id = add_cell('1', '', 0, 0, 0, 0, style_arrow, edge=True, source=mcp_id, target=db_id)
    add_cell(arrow4_id, 'Query SQL', 0, 0, 70, 20, style_label)
    
    # PostgreSQL -> MCP (powrót)
    arrow5_id = add_cell('1', '', 0, 0, 0, 0, style_arrow_dashed, edge=True, source=db_id, target=mcp_id)
    add_cell(arrow5_id, 'Wyniki', 0, 0, 50, 20, style_label)
    
    # MCP -> Agent (powrót)
    arrow6_id = add_cell('1', '', 0, 0, 0, 0, style_arrow_dashed, edge=True, source=mcp_id, target=agent_id)
    add_cell(arrow6_id, 'Dane', 0, 0, 40, 20, style_label)
    
    # Agent -> Chat (powrót)
    arrow7_id = add_cell('1', '', 0, 0, 0, 0, style_arrow_dashed, edge=True, source=agent_id, target=chat_id)
    add_cell(arrow7_id, 'Odpowiedź', 0, 0, 70, 20, style_label)
    
    # Przepływ danych - lewo
    flow_text = '''Jak to działa?
1. Użytkownik pyta (chat) lub mówi (avatar)
2. AI Agent rozumie i wywołuje MCP Server
3. MCP Server wykonuje zapytanie do PostgreSQL (RLS)
4. Agent odpowiada tekstem lub głosem'''
    add_cell('1', flow_text, 50, 650, 450, 100, style_text)
    
    # Korzyści - prawo
    benefits_text = '''Korzyści:
✓ Chat + Avatar głosowy
✓ Bezpieczne dane (RLS)
✓ MCP Server (standard)
✓ Wszystko w Azure'''
    add_cell('1', benefits_text, 700, 650, 350, 100, style_text)
    
    # MCP badge
    add_cell('1', 'MCP', 620, 370, 60, 30, 'rounded=1;whiteSpace=wrap;html=1;fillColor=#FFEB3B;strokeColor=#000000;strokeWidth=2;fontStyle=1;fontSize=9;fontColor=#000000;')
    
    return mxfile

def prettify_xml(elem):
    """Formatuje XML do czytelnej formy"""
    rough_string = ET.tostring(elem, encoding='unicode')
    reparsed = minidom.parseString(rough_string)
    return reparsed.toprettyxml(indent="  ")

# Wygeneruj diagram
print("🎨 Generuję diagram Draw.io...")
diagram = create_drawio_diagram()

# Zapisz do pliku
xml_string = prettify_xml(diagram)

with open('/workspace/architecture-zava-agent.drawio', 'w', encoding='utf-8') as f:
    f.write(xml_string)

print("✅ Diagram Draw.io został wygenerowany:")
print("   - architecture-zava-agent.drawio")
print()
print("📖 Jak użyć:")
print("   1. Otwórz https://app.diagrams.net (Draw.io)")
print("   2. File → Open From → Device")
print("   3. Wybierz architecture-zava-agent.drawio")
print("   4. Edytuj dowolny element (pełna swoboda!)")
print("   5. File → Export As → VSDX (Visio)")
print()
print("💡 Draw.io jest darmowy i działa w przeglądarce!")
print("   Każdy element jest osobno edytowalny:")
print("   - Kolory, rozmiary, tekst")
print("   - Pozycje (przeciągnij)")
print("   - Strzałki, etykiety")
print()
print("✨ Eksport do Visio (.vsdx) dostępny w Draw.io!")
