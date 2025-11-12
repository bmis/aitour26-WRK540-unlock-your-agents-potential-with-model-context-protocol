"""
Generator szczegółowego diagramu architektury w formacie Draw.io (.drawio / .xml)
Pełna wersja techniczna z wszystkimi komponentami
"""

import xml.etree.ElementTree as ET
from xml.dom import minidom

def create_detailed_drawio():
    """Tworzy szczegółowy diagram architektury w formacie Draw.io XML"""
    
    # Root element
    mxfile = ET.Element('mxfile', {
        'host': 'app.diagrams.net',
        'modified': '2025-10-31T12:00:00.000Z',
        'agent': 'Python Generator',
        'version': '21.1.0',
        'type': 'device'
    })
    
    diagram = ET.SubElement(mxfile, 'diagram', {
        'name': 'Architektura Zava Agent - Szczegółowa',
        'id': 'zava-architecture-detailed'
    })
    
    mxGraphModel = ET.SubElement(diagram, 'mxGraphModel', {
        'dx': '2000',
        'dy': '1200',
        'grid': '1',
        'gridSize': '10',
        'guides': '1',
        'tooltips': '1',
        'connect': '1',
        'arrows': '1',
        'fold': '1',
        'page': '1',
        'pageScale': '1',
        'pageWidth': '1600',
        'pageHeight': '1200',
        'math': '0',
        'shadow': '0'
    })
    
    root = ET.SubElement(mxGraphModel, 'root')
    
    # Cells (wymagane przez Draw.io)
    ET.SubElement(root, 'mxCell', {'id': '0'})
    ET.SubElement(root, 'mxCell', {'id': '1', 'parent': '0'})
    
    # Style definitions
    styles = {
        'client': 'rounded=1;whiteSpace=wrap;html=1;fillColor=#FFE6CC;strokeColor=#D79B00;strokeWidth=2;fontStyle=1;fontSize=12;',
        'webapp': 'rounded=1;whiteSpace=wrap;html=1;fillColor=#FFF4E6;strokeColor=#FFA500;strokeWidth=2;fontStyle=1;fontSize=11;',
        'agent': 'rounded=1;whiteSpace=wrap;html=1;fillColor=#E1D5E7;strokeColor=#9673A6;strokeWidth=2;fontStyle=1;fontSize=11;',
        'mcp': 'rounded=1;whiteSpace=wrap;html=1;fillColor=#FFE6E6;strokeColor=#FF6B6B;strokeWidth=2;fontStyle=1;fontSize=11;',
        'db': 'rounded=1;whiteSpace=wrap;html=1;fillColor=#DAE8FC;strokeColor=#6C8EBF;strokeWidth=2;fontStyle=1;fontSize=11;',
        'azure': 'rounded=1;whiteSpace=wrap;html=1;fillColor=#F5F5F5;strokeColor=#0078D4;strokeWidth=3;dashed=1;dashPattern=8 8;',
        'container': 'rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#666666;strokeWidth=2;dashed=1;dashPattern=4 4;',
        'arrow': 'endArrow=classic;html=1;strokeWidth=2;strokeColor=#000000;',
        'arrow_data': 'endArrow=classic;html=1;strokeWidth=2;strokeColor=#0078D4;',
        'arrow_return': 'endArrow=classic;html=1;strokeWidth=2;strokeColor=#00AA00;dashed=1;',
        'title': 'text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;whiteSpace=wrap;rounded=0;fontSize=20;fontStyle=1;',
        'subtitle': 'text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;whiteSpace=wrap;rounded=0;fontSize=12;fontStyle=2;fontColor=#666666;',
        'label': 'edgeLabel;html=1;align=center;verticalAlign=middle;resizable=0;points=[];fontSize=10;fontStyle=1;labelBackgroundColor=#FFEB3B;',
        'group_title': 'text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=top;whiteSpace=wrap;rounded=0;fontSize=13;fontStyle=1;fontColor=#0078D4;',
        'component': 'rounded=1;whiteSpace=wrap;html=1;fillColor=#D5E8D4;strokeColor=#82B366;strokeWidth=2;fontSize=10;',
    }
    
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
    
    # ===== NAGŁÓWEK =====
    add_cell('1', 'Architektura Zava Agent - Szczegółowa', 400, 20, 800, 40, styles['title'])
    add_cell('1', 'Microsoft AI Tour 2026 - WRK540', 600, 65, 400, 25, styles['subtitle'])
    
    # ===== AZURE CLOUD TŁO =====
    azure_id = add_cell('1', 'Microsoft Azure', 50, 150, 1500, 950, styles['azure'])
    
    # ===== CLIENT LAYER =====
    add_cell('1', 'Warstwa Kliencka', 70, 170, 180, 30, styles['group_title'])
    
    # Klient
    client_container = add_cell('1', '', 70, 200, 280, 350, styles['container'])
    browser_id = add_cell('1', 'Przeglądarka\nWeb', 90, 220, 120, 60, styles['client'])
    chat_id = add_cell('1', 'Interfejs\nChat', 90, 300, 120, 60, styles['client'])
    voice_id = add_cell('1', 'Interfejs\nAudio/Video', 90, 380, 120, 60, styles['client'])
    webrtc_id = add_cell('1', 'WebRTC\n+ Avatar', 220, 300, 110, 80, styles['client'])
    
    # ===== FASTAPI WEB APP =====
    add_cell('1', 'Aplikacja FastAPI', 420, 170, 200, 30, styles['group_title'])
    
    webapp_container = add_cell('1', 'Azure Container Apps', 420, 200, 350, 350, styles['container'])
    fastapi_id = add_cell('1', 'FastAPI\nServer', 440, 220, 140, 60, styles['webapp'])
    rest_id = add_cell('1', 'REST API\nEndpoints', 440, 300, 140, 50, styles['webapp'])
    websocket_id = add_cell('1', 'WebSocket\nHandler', 440, 370, 140, 50, styles['webapp'])
    static_id = add_cell('1', 'Static Files\n(HTML/JS/CSS)', 440, 440, 140, 60, styles['webapp'])
    
    realtime_id = add_cell('1', 'Azure OpenAI\nRealtime API', 600, 300, 150, 80, styles['webapp'])
    
    # ===== AZURE AI FOUNDRY =====
    add_cell('1', 'Azure AI Foundry', 850, 170, 200, 30, styles['group_title'])
    
    ai_container = add_cell('1', 'AI Agent Service', 850, 200, 320, 350, styles['container'])
    agent_id = add_cell('1', 'Agent\nService', 870, 220, 130, 60, styles['agent'])
    gpt4o_id = add_cell('1', 'GPT-4o-mini\nModel', 870, 300, 130, 50, styles['agent'])
    embedding_id = add_cell('1', 'text-embedding\n-3-small', 870, 370, 130, 50, styles['agent'])
    
    orchestration_id = add_cell('1', 'Orkiestracja\nAgent', 1020, 240, 130, 60, styles['agent'])
    memory_id = add_cell('1', 'Pamięć\nKontekstu', 1020, 320, 130, 60, styles['agent'])
    tools_id = add_cell('1', 'Narzędzia\n(Tools)', 1020, 400, 130, 60, styles['agent'])
    
    # ===== MODEL CONTEXT PROTOCOL =====
    add_cell('1', 'Model Context Protocol', 1250, 170, 250, 30, styles['group_title'])
    
    mcp_container = add_cell('1', 'MCP Server', 1250, 200, 280, 350, styles['container'])
    mcp_server_id = add_cell('1', 'MCP Server\nSales Analysis', 1270, 220, 150, 60, styles['mcp'])
    
    tool1_id = add_cell('1', 'get_sales_data', 1270, 300, 120, 40, styles['component'])
    tool2_id = add_cell('1', 'search_products', 1270, 350, 120, 40, styles['component'])
    tool3_id = add_cell('1', 'get_customer_info', 1270, 400, 120, 40, styles['component'])
    tool4_id = add_cell('1', 'analyze_trends', 1270, 450, 120, 40, styles['component'])
    
    protocol_id = add_cell('1', 'MCP\nProtocol', 1410, 310, 100, 80, styles['mcp'])
    
    # ===== DATA LAYER =====
    add_cell('1', 'Warstwa Danych', 70, 620, 180, 30, styles['group_title'])
    
    data_container = add_cell('1', 'PostgreSQL 17', 70, 650, 700, 420, styles['container'])
    
    postgres_id = add_cell('1', 'PostgreSQL\nServer', 90, 680, 150, 70, styles['db'])
    pgvector_id = add_cell('1', 'pgvector\nExtension', 90, 770, 150, 50, styles['db'])
    rls_id = add_cell('1', 'Row Level\nSecurity (RLS)', 90, 840, 150, 60, styles['db'])
    
    # Tabele
    add_cell('1', 'Tabele:', 270, 670, 80, 30, styles['group_title'])
    table1_id = add_cell('1', 'products\n(SKU, nazwa)', 270, 700, 140, 50, styles['db'])
    table2_id = add_cell('1', 'sales\n(sprzedaż)', 270, 760, 140, 50, styles['db'])
    table3_id = add_cell('1', 'customers\n(klienci)', 270, 820, 140, 50, styles['db'])
    table4_id = add_cell('1', 'stores\n(lokalizacje)', 270, 880, 140, 50, styles['db'])
    table5_id = add_cell('1', 'embeddings\n(wektory)', 270, 940, 140, 50, styles['db'])
    
    # RLS Policies
    add_cell('1', 'RLS Policies:', 440, 670, 120, 30, styles['group_title'])
    policy1_id = add_cell('1', '8 Lokalizacji\nTauron', 440, 700, 140, 50, styles['db'])
    policy2_id = add_cell('1', 'Centrala\n(pełny dostęp)', 440, 760, 140, 50, styles['db'])
    policy3_id = add_cell('1', 'store_uuid\nFiltrowanie', 440, 820, 140, 50, styles['db'])
    
    # Semantic Search
    semantic_id = add_cell('1', 'Semantic\nSearch\n(pgvector)', 610, 740, 140, 80, styles['db'])
    
    # ===== INFRASTRUCTURE =====
    add_cell('1', 'Infrastruktura jako Kod', 850, 620, 250, 30, styles['group_title'])
    
    iac_container = add_cell('1', '', 850, 650, 680, 200, styles['container'])
    bicep_id = add_cell('1', 'Azure Bicep\nTemplates', 870, 670, 150, 60, styles['component'])
    deployment_id = add_cell('1', 'Deployment\nScripts', 870, 750, 150, 60, styles['component'])
    
    resources = [
        'AI Foundry Project',
        'Container Apps',
        'PostgreSQL Server',
        'Application Insights',
        'Key Vault',
        'Virtual Network'
    ]
    
    x_pos = 1050
    for i, resource in enumerate(resources):
        add_cell('1', resource, x_pos + (i % 3) * 150, 670 + (i // 3) * 70, 130, 50, styles['component'])
    
    # ===== MONITORING =====
    add_cell('1', 'Monitoring', 850, 890, 150, 30, styles['group_title'])
    insights_id = add_cell('1', 'Application\nInsights', 870, 920, 150, 60, styles['component'])
    logs_id = add_cell('1', 'Logs +\nMetrics', 1050, 920, 150, 60, styles['component'])
    alerts_id = add_cell('1', 'Alerts +\nDashboards', 1230, 920, 150, 60, styles['component'])
    
    # ===== STRZAŁKI - GŁÓWNY PRZEPŁYW =====
    # Client -> FastAPI
    arrow1 = add_cell('1', '', 0, 0, 0, 0, styles['arrow'], edge=True, source=chat_id, target=rest_id)
    add_cell(arrow1, 'HTTP', 0, 0, 40, 20, styles['label'])
    
    arrow2 = add_cell('1', '', 0, 0, 0, 0, styles['arrow'], edge=True, source=voice_id, target=websocket_id)
    add_cell(arrow2, 'WebSocket', 0, 0, 70, 20, styles['label'])
    
    arrow3 = add_cell('1', '', 0, 0, 0, 0, styles['arrow'], edge=True, source=webrtc_id, target=realtime_id)
    add_cell(arrow3, 'WebRTC', 0, 0, 60, 20, styles['label'])
    
    # FastAPI -> Agent
    arrow4 = add_cell('1', '', 0, 0, 0, 0, styles['arrow_data'], edge=True, source=rest_id, target=agent_id)
    add_cell(arrow4, 'API Call', 0, 0, 60, 20, styles['label'])
    
    arrow5 = add_cell('1', '', 0, 0, 0, 0, styles['arrow_data'], edge=True, source=websocket_id, target=agent_id)
    add_cell(arrow5, 'Stream', 0, 0, 50, 20, styles['label'])
    
    # Agent -> Orchestration
    arrow6 = add_cell('1', '', 0, 0, 0, 0, styles['arrow'], edge=True, source=agent_id, target=orchestration_id)
    add_cell(arrow6, 'Intent', 0, 0, 40, 20, styles['label'])
    
    # Orchestration -> Tools
    arrow7 = add_cell('1', '', 0, 0, 0, 0, styles['arrow'], edge=True, source=orchestration_id, target=tools_id)
    add_cell(arrow7, 'Function Call', 0, 0, 80, 20, styles['label'])
    
    # Tools -> MCP
    arrow8 = add_cell('1', '', 0, 0, 0, 0, styles['arrow_data'], edge=True, source=tools_id, target=mcp_server_id)
    add_cell(arrow8, 'MCP Request', 0, 0, 80, 20, styles['label'])
    
    # MCP -> Protocol
    arrow9 = add_cell('1', '', 0, 0, 0, 0, styles['arrow'], edge=True, source=mcp_server_id, target=protocol_id)
    
    # MCP Tools -> PostgreSQL
    arrow10 = add_cell('1', '', 0, 0, 0, 0, styles['arrow_data'], edge=True, source=tool1_id, target=postgres_id)
    add_cell(arrow10, 'SQL Query', 0, 0, 70, 20, styles['label'])
    
    # PostgreSQL -> pgvector
    arrow11 = add_cell('1', '', 0, 0, 0, 0, styles['arrow'], edge=True, source=postgres_id, target=pgvector_id)
    
    # pgvector -> Semantic Search
    arrow12 = add_cell('1', '', 0, 0, 0, 0, styles['arrow'], edge=True, source=pgvector_id, target=semantic_id)
    add_cell(arrow12, 'Vector Search', 0, 0, 80, 20, styles['label'])
    
    # RLS enforcement
    arrow13 = add_cell('1', '', 0, 0, 0, 0, styles['arrow'], edge=True, source=rls_id, target=table4_id)
    add_cell(arrow13, 'Filter', 0, 0, 40, 20, styles['label'])
    
    # POWRÓT DANYCH (strzałki przerywane)
    arrow14 = add_cell('1', '', 0, 0, 0, 0, styles['arrow_return'], edge=True, source=postgres_id, target=tool1_id)
    add_cell(arrow14, 'Results', 0, 0, 50, 20, styles['label'])
    
    arrow15 = add_cell('1', '', 0, 0, 0, 0, styles['arrow_return'], edge=True, source=mcp_server_id, target=tools_id)
    add_cell(arrow15, 'Data', 0, 0, 40, 20, styles['label'])
    
    arrow16 = add_cell('1', '', 0, 0, 0, 0, styles['arrow_return'], edge=True, source=orchestration_id, target=agent_id)
    add_cell(arrow16, 'Response', 0, 0, 60, 20, styles['label'])
    
    arrow17 = add_cell('1', '', 0, 0, 0, 0, styles['arrow_return'], edge=True, source=agent_id, target=rest_id)
    add_cell(arrow17, 'JSON', 0, 0, 40, 20, styles['label'])
    
    arrow18 = add_cell('1', '', 0, 0, 0, 0, styles['arrow_return'], edge=True, source=rest_id, target=chat_id)
    add_cell(arrow18, 'Answer', 0, 0, 50, 20, styles['label'])
    
    # Embedding flow
    arrow19 = add_cell('1', '', 0, 0, 0, 0, styles['arrow_data'], edge=True, source=agent_id, target=embedding_id)
    add_cell(arrow19, 'Text', 0, 0, 35, 20, styles['label'])
    
    arrow20 = add_cell('1', '', 0, 0, 0, 0, styles['arrow_data'], edge=True, source=embedding_id, target=semantic_id)
    add_cell(arrow20, 'Vector', 0, 0, 45, 20, styles['label'])
    
    # Monitoring
    arrow21 = add_cell('1', '', 0, 0, 0, 0, styles['arrow'], edge=True, source=fastapi_id, target=insights_id)
    arrow22 = add_cell('1', '', 0, 0, 0, 0, styles['arrow'], edge=True, source=agent_id, target=insights_id)
    arrow23 = add_cell('1', '', 0, 0, 0, 0, styles['arrow'], edge=True, source=postgres_id, target=insights_id)
    
    return mxfile

def prettify_xml(elem):
    """Formatuje XML do czytelnej formy"""
    rough_string = ET.tostring(elem, encoding='unicode')
    reparsed = minidom.parseString(rough_string)
    return reparsed.toprettyxml(indent="  ")

# Wygeneruj diagram
print("🎨 Generuję szczegółowy diagram Draw.io...")
diagram = create_detailed_drawio()

# Zapisz do pliku
xml_string = prettify_xml(diagram)

with open('/workspace/architecture-zava-agent-detailed.drawio', 'w', encoding='utf-8') as f:
    f.write(xml_string)

print("✅ Szczegółowy diagram Draw.io został wygenerowany!")
print("   📁 Plik: architecture-zava-agent-detailed.drawio")
print()
print("📊 Zawiera:")
print("   ✓ Warstwa Kliencka: Przeglądarka, Chat, Audio/Video, WebRTC Avatar")
print("   ✓ FastAPI: REST API, WebSocket, Static Files, Azure OpenAI Realtime")
print("   ✓ Azure AI Foundry: Agent Service, GPT-4o-mini, Embeddings, Orkiestracja")
print("   ✓ MCP Server: 4 narzędzia (get_sales_data, search_products, ...)")
print("   ✓ PostgreSQL: Tabele, pgvector, RLS (8 lokalizacji + Centrala)")
print("   ✓ Infrastruktura: Bicep templates, Deployment scripts")
print("   ✓ Monitoring: Application Insights, Logs, Alerts")
print()
print("📖 Jak użyć:")
print("   1. Otwórz https://app.diagrams.net")
print("   2. File → Open From → Device")
print("   3. Wybierz architecture-zava-agent-detailed.drawio")
print("   4. Edytuj wszystko - pełna kontrola!")
print("   5. File → Export As → VSDX (Visio)")
print()
print("🎯 Każdy komponent jest osobnym obiektem - możesz:")
print("   • Przesuwać wszystkie elementy")
print("   • Zmieniać kolory, rozmiary, czcionki")
print("   • Dodawać/usuwać strzałki")
print("   • Edytować etykiety")
print("   • Grupować komponenty")
print()
print("✨ Eksport do Visio (.vsdx) w Draw.io działa idealnie!")
