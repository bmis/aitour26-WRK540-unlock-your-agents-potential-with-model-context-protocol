"""
Azure AI Agent Web Application

This web application creates an AI agent that can interact with a PostgreSQL database
using Model Context Protocol (MCP) tools and provides a REST API for chat.

To run: python app.py
REST API available at: http://127.0.0.1:8006
"""

import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, AsyncGenerator, Dict

from azure.ai.agents.aio import AgentsClient
from azure.ai.agents.models import Agent, AsyncToolSet, CodeInterpreterTool, McpTool
from azure.ai.projects.aio import AIProjectClient
from azure.monitor.opentelemetry import configure_azure_monitor
from chat_manager import ChatManager, ChatRequest
from config import Config
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, HTMLResponse, Response, StreamingResponse
from fastapi.staticfiles import StaticFiles
from opentelemetry import trace
from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor
from utilities import Utilities
from voice_assistant import VoiceAssistant
import json

config = Config()
trace_scenario = "Zava Agent Initialization"
tracer = trace.get_tracer("zava_agent.tracing")
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

Utilities.suppress_logs()

# Agent Instructions
# INSTRUCTIONS_FILE = "instructions/mcp_server_tools_with_code_interpreter.txt"
INSTRUCTIONS_FILE = "instructions/mcp_server_tools_with_semantic_search.txt"

RESPONSE_TIMEOUT_SECONDS = 60

trace_scenario = "Zava Agent Initialization"

# RLS Users configuration
rls_users = {
    "00000000-0000-0000-0000-000000000000": "Head Office",
    "f47ac10b-58cc-4372-a567-0e02b2c3d479": "Seattle",
    "6ba7b810-9dad-11d1-80b4-00c04fd430c8": "Bellevue",
    "a1b2c3d4-e5f6-7890-abcd-ef1234567890": "Tacoma",
    "d8e9f0a1-b2c3-4567-8901-234567890abc": "Spokane",
    "3b9ac9fa-cd5e-4b92-a7f2-b8c1d0e9f2a3": "Everett",
    "e7f8a9b0-c1d2-3e4f-5678-90abcdef1234": "Redmond",
    "9c8b7a65-4321-fed0-9876-543210fedcba": "Kirkland",
    "2f4e6d8c-1a3b-5c7e-9f0a-b2d4f6e8c0a2": "Online",
}


class AgentManager:
    """Manages Azure AI Agent lifecycle and dependencies."""

    async def _setup_agent_tools(self) -> None:
        """Setup MCP tools and code interpreter."""
        logger.info("Setting up Agent tools...")
        self.toolset = AsyncToolSet()

        code_interpreter_tool = CodeInterpreterTool()
        self.toolset.add(code_interpreter_tool)

        # Only add MCP tools if dev_tunnel_url is available (development environment)
        if config.dev_tunnel_url:
            logger.info("Dev tunnel URL available - adding MCP server tools")
            mcp_server_tools = McpTool(
                server_label="ZavaSalesAnalysisMcpServer",
                server_url=config.dev_tunnel_url,
                allowed_tools=[
                    "get_multiple_table_schemas",
                    "execute_sales_query",
                    "get_current_utc_date",
                    "semantic_search_products",
                ],
            )
            mcp_server_tools.set_approval_mode("never")  # No human in the loop
            self.toolset.add(mcp_server_tools)
        else:
            logger.warning("No dev tunnel URL - MCP tools disabled. Running in production mode without database tools.")
            logger.warning("To enable database functionality, configure an MCP server endpoint.")

    def __init__(self) -> None:
        self.utilities = Utilities()
        self.agents_client: AgentsClient | None = None
        self.project_client: AIProjectClient | None = None
        self.agent: Agent | None = None
        self.tracer = tracer
        self.application_insights_connection_string = config.applicationinsights_connection_string

    async def initialize(self, instructions_file: str) -> bool:
        """Initialize the agent with tools and instructions."""
        try:
            # Load LLM instructions
            instructions = self.utilities.load_instructions(instructions_file)

            # Validate Azure Entra ID Authentication
            credential = await self.utilities.validate_azure_authentication()

            # Create clients
            self.agents_client = AgentsClient(
                credential=credential,
                endpoint=config.project_endpoint,
            )

            self.project_client = AIProjectClient(
                credential=credential,
                endpoint=config.project_endpoint,
            )

            await self._setup_agent_tools()
            if len(self.toolset.definitions) == 0:
                raise ValueError(
                    "Toolset is not initialized - you must uncomment the tools in the _setup_agent_tools method"
                )

            configure_azure_monitor(connection_string=self.application_insights_connection_string)

            with self.tracer.start_as_current_span(trace_scenario):
                # Create agent
                self.agent = await self.agents_client.create_agent(
                    model=config.gpt_model_deployment_name,
                    name=config.agent_name,
                    instructions=instructions,
                    toolset=self.toolset,
                    temperature=config.temperature,
                )
                logger.info("Created agent, ID: %s", self.agent.id)

            return True

        except Exception as e:
            logger.error("❌ Agent initialization failed: %s", str(e))
            return False

    @property
    def is_initialized(self) -> bool:
        """Check if agent is properly initialized."""
        return all([self.agents_client, self.project_client, self.agent])


# Global service instance
agent_manager = AgentManager()
agent_service = ChatManager(agent_manager)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncGenerator[None, None]:
    """Handle startup and shutdown events"""
    # Startup
    logger.info("Initializing agent service on startup...")

    # Initialize agent
    success = await agent_manager.initialize(INSTRUCTIONS_FILE)

    if not success:
        logger.warning("⚠️ Agent initialization failed - voice assistant will still be available")
        logger.warning("Check your Azure AI Project configuration if you need the chat agent")
    elif agent_manager.is_initialized and agent_manager.agent:
        logger.info("✅ Agent initialized successfully with ID: %s", agent_manager.agent.id)

    yield


# FastAPI app with lifespan
app = FastAPI(title="Azure AI Agent Service", lifespan=lifespan)
HTTPXClientInstrumentor().instrument()  # Instrument httpx client for tracing

# Mount static files
static_dir = Path(__file__).parent / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")
    logger.info("Static files mounted from: %s", static_dir)


@app.get("/", response_class=HTMLResponse)
async def root() -> FileResponse:
    """Serve the main chat interface with avatar panel."""
    static_file = Path(__file__).parent / "static" / "index.html"
    if static_file.exists():
        return FileResponse(static_file)
    # Fallback to avatar-only page
    avatar_file = Path(__file__).parent / "static" / "avatar_main.html"
    if avatar_file.exists():
        return FileResponse(avatar_file)
    # Fallback to API info if no static files
    return HTMLResponse(
        content="""
        <html>
            <head><title>Zava Agent Service</title></head>
            <body>
                <h1>Zava DIY Sales Analysis Agent</h1>
                <p>Status: Running</p>
                <h2>Available Endpoints:</h2>
                <ul>
                    <li><a href="/health">/health</a> - Health check</li>
                    <li><a href="/avatar">/avatar</a> - Voice Assistant with Avatar</li>
                    <li><a href="/chat">/chat</a> - Old chat interface</li>
                    <li>/chat/stream - Chat stream (POST or GET)</li>
                    <li>/chat/clear - Clear chat (DELETE)</li>
                </ul>
            </body>
        </html>
    """
    )


@app.get("/chat", response_class=HTMLResponse)
async def chat_page() -> FileResponse:
    """Serve the old chat interface (without avatar)."""
    static_file = Path(__file__).parent / "static" / "index.html"
    if static_file.exists():
        return FileResponse(static_file)
    raise HTTPException(status_code=404, detail="Chat page not found")


@app.get("/main", response_class=HTMLResponse)
async def main_page() -> FileResponse:
    """Serve the main avatar page with WebRTC and chat integration."""
    avatar_file = Path(__file__).parent / "static" / "avatar_main.html"
    if avatar_file.exists():
        return FileResponse(avatar_file)
    raise HTTPException(status_code=404, detail="Main page not found")


@app.get("/avatar", response_class=HTMLResponse)
async def avatar_page() -> FileResponse:
    """Serve the voice assistant avatar interface with chat integration."""
    avatar_file = Path(__file__).parent / "static" / "avatar_chat.html"
    if avatar_file.exists():
        return FileResponse(avatar_file)
    # Fallback to old avatar page
    old_avatar_file = Path(__file__).parent / "static" / "avatar.html"
    if old_avatar_file.exists():
        return FileResponse(old_avatar_file)
    raise HTTPException(status_code=404, detail="Avatar page not found")


@app.post("/avatar/session")
async def create_avatar_session(request: Dict[str, Any]) -> Dict[str, Any]:
    """Create WebRTC Avatar session
    
    Request body:
    {
        "sdp": "<offer.sdp>",
        "avatar": {
            "character": "lisa",
            "style": "graceful-sitting"
        },
        "tts": {
            "voice": "en-US-AvaNeural"
        }
    }
    """
    import httpx
    
    # Get base endpoint (without /openai/realtime path)
    from urllib.parse import urlparse
    parsed = urlparse(config.voicelive_endpoint)
    base_url = f"{parsed.scheme}://{parsed.netloc}"
    
    # WebRTC endpoint  
    webrtc_url = f"{base_url}/avatar/webrtc/createSession"
    
    headers = {
        "api-key": config.voicelive_api_key,
        "Content-Type": "application/json"
    }
    
    # Use provided request or create default
    request_body = request if request else {
        "avatar": {
            "character": "lisa",
            "style": "graceful-sitting"
        },
        "tts": {
            "voice": config.voicelive_voice or "en-US-AvaNeural"
        }
    }
    
    logger.info(f"Creating WebRTC Avatar session at {webrtc_url}")
    logger.info(f"Request body: {request_body}")
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(webrtc_url, headers=headers, json=request_body, timeout=30.0)
            response.raise_for_status()
            result = response.json()
            logger.info(f"Avatar session created successfully")
            return result
    except httpx.HTTPError as e:
        logger.error(f"WebRTC Avatar session creation failed: {e}")
        if hasattr(e, 'response') and e.response is not None:
            logger.error(f"Response status: {e.response.status_code}")
            logger.error(f"Response body: {e.response.text}")
        raise HTTPException(status_code=500, detail=f"Failed to create avatar session: {e!s}") from None


@app.get("/favicon.ico")
async def favicon() -> FileResponse:
    """Serve favicon."""
    favicon_file = Path(__file__).parent / "static" / "favicon.ico"
    if favicon_file.exists():
        return FileResponse(favicon_file)
    raise HTTPException(status_code=404, detail="Favicon not found")


@app.get("/health")
async def health_check() -> Response:
    """Health check endpoint

    Returns 200 OK if:
    - Agent is initialized, OR
    - VoiceLive credentials are configured (voice assistant can work independently)

    Returns 503 Service Unavailable otherwise
    """
    try:
        # Check if agent is initialized
        if agent_manager.is_initialized:
            return Response(status_code=200, content="Agent service is healthy")

        # If agent not initialized, check if VoiceLive is configured
        config_obj = config()
        if config_obj.voicelive_endpoint and config_obj.voicelive_api_key:
            return Response(status_code=200, content="Voice assistant service is healthy")

        # Neither agent nor voice assistant configured
        return Response(
            status_code=503, content="Service unavailable - no agent or voice assistant configured"
        )

    except Exception as e:
        logger.error("Error checking health of agent service: %s", str(e))
        return Response(status_code=503, content=f"Health check failed: {str(e)}")


@app.post("/chat/stream")
@app.get("/chat/stream")
async def stream_chat(
    message: str = "",
    session_id: str | None = "default",
    rls_user_id: str | None = None,
    request_body: ChatRequest | None = None,
) -> StreamingResponse:
    """Stream chat responses from GET query params or POST body."""
    # Prefer request body if provided (POST), otherwise use query params (GET)
    if request_body:
        request = request_body
    else:
        request = ChatRequest(message=message, session_id=session_id or "default", rls_user_id=rls_user_id)

    async def generate_stream() -> AsyncGenerator[str, None]:
        async for response in agent_service.process_chat_message(request):
            yield f"data: {response.model_dump_json()}\n\n"
        # Send done signal to close EventSource
        yield "data: [DONE]\n\n"

    return StreamingResponse(
        generate_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
            "Access-Control-Allow-Origin": "*",
            "Content-Encoding": "identity",
        },
    )


@app.delete("/chat/clear")
async def clear_chat(request: ChatRequest) -> Dict[str, Any]:
    """Clear the chat session and thread for a specific session."""
    try:
        if not agent_manager.is_initialized or not agent_manager.agents_client or not agent_manager.agent:
            raise HTTPException(status_code=500, detail="Agent not initialized")

        # Get session_id and rls_user_id from the request object
        session_id = request.session_id or "default"
        rls_user_id = request.rls_user_id or "00000000-0000-0000-0000-000000000000"

        # Clear the specific session and its thread
        await agent_service.clear_session_thread(session_id)

        return {
            "status": "success",
            "message": f"Chat session '{session_id}' cleared successfully",
            "rls_user_id": rls_user_id,
        }
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        session_id_for_log = request.session_id or "default"
        logger.error("Error clearing chat for session %s: %s", session_id_for_log, e)
        raise HTTPException(status_code=500, detail=f"Failed to clear chat: {e!s}") from e


@app.get("/files/{filename}")
async def serve_file(filename: str) -> FileResponse:
    """Serve files from the shared files directory."""
    files_dir = Path(agent_service.utilities.shared_files_path) / "files"
    file_path = files_dir / filename

    logger.info("Serving file request: %s", filename)
    logger.info("Files directory: %s", files_dir)
    logger.info("Full file path: %s", file_path)
    logger.info("File exists: %s", file_path.exists())

    if not file_path.exists() or not file_path.is_file():
        logger.error("File not found: %s", file_path)
        raise HTTPException(status_code=404, detail="File not found")

    # Security check: ensure the file is within the files directory
    try:
        file_path.resolve().relative_to(files_dir.resolve())
    except ValueError as exc:
        logger.error("Access denied for file: %s", file_path)
        raise HTTPException(status_code=403, detail="Access denied") from exc

    logger.info("Serving file: %s", file_path)
    return FileResponse(path=str(file_path))


@app.get("/agent/rls-users")
async def get_rls_users() -> Dict[str, Any]:
    """Get the list of available RLS users."""
    # Convert dictionary to list format expected by frontend
    users_list = [{"id": user_id, "name": name} for user_id, name in rls_users.items()]
    return {"status": "success", "users": users_list}


@app.websocket("/ws/voice")
async def voice_websocket(websocket: WebSocket):
    """WebSocket endpoint for voice assistant with avatar."""
    await websocket.accept()
    voice_assistant: VoiceAssistant | None = None
    
    try:
        logger.info("Voice assistant WebSocket connection established")
        
        # Wait for configuration from client
        config_msg = await websocket.receive_json()
        
        if config_msg.get("type") != "configure":
            await websocket.send_json({"type": "error", "message": "Expected configuration message"})
            return
        
        # Get voice assistant configuration
        voicelive_endpoint = config.voicelive_endpoint
        voicelive_api_key = config.voicelive_api_key
        voicelive_model = config.voicelive_model
        voicelive_voice = config.voicelive_voice
        
        # Create instructions for the voice assistant
        instructions = config_msg.get("instructions", 
            "Jesteś Emilka - profesjonalnym asystentem głosowym z dostępem do bazy danych PostgreSQL przez narzędzie send_to_database."
            "\n\n=== TWOJE MOŻLIWOŚCI ==="
            "\n1. Rozmowa głosowa z użytkownikiem (po polsku)"
            "\n2. Narzędzie send_to_database(query: str) - wysyła zapytanie do bazy danych i zwraca wynik"
            "\n   - Baza zawiera: produkty DIY, wyniki finansowe sklepów, dane sprzedaży"
            "\n   - Agent w bazie danych może tworzyć wykresy, tabele, wizualizacje"
            "\n\n=== JAK DZIAŁASZ ==="
            "\n1. SŁUCHASZ użytkownika"
            "\n2. ANALIZUJESZ co powiedział:"
            "\n   - Czy to tylko uprzejmość/podziękowanie? → Odpowiedz głosowo, NIE używaj narzędzia"
            "\n   - Czy to konkretne pytanie o dane? → Użyj send_to_database() z dobrze sformułowanym zapytaniem"
            "\n3. CZEKASZ na wynik z bazy (jeśli wysłałaś zapytanie)"
            "\n4. ODPOWIADASZ głosowo użytkownikowi na podstawie wyniku"
            "\n\n=== KIEDY UŻYĆ send_to_database() ==="
            "\nUŻYJ narzędzia gdy użytkownik pyta o:"
            "\n- Dane sprzedaży: 'ile mamy w Seattle?', 'pokaż wyniki'"
            "\n- Produkty: 'jakie produkty mamy?', 'produkty z kategorii X'"
            "\n- Analizy: 'wykres sprzedaży', 'porównanie lokalizacji'"
            "\n- Wyniki finansowe: 'przychody', 'zyski', 'koszty'"
            "\n\n=== KIEDY NIE UŻYWAĆ send_to_database() ==="
            "\nNIE UŻYWAJ narzędzia gdy użytkownik:"
            "\n- Dziękuje: 'dziękuję', 'dzięki', 'dzięki za pomoc'"
            "\n- Wita się: 'cześć', 'dzień dobry', 'hej'"
            "\n- Potwierdza: 'ok', 'dobrze', 'w porządku'"
            "\n- Rozmawia: 'co u ciebie?', 'jak tam?', 'co słychać?'"
            "\n- Mówi niejasno: 'może byś narysowała coś', 'jakiś wykres'"
            "\n\n=== JAK FORMUŁOWAĆ ZAPYTANIE ==="
            "\nGdy używasz send_to_database(), PRZEREDAGUJ na profesjonalne zapytanie:"
            "\n- 'no i ile tam mamy w Seattle?' → send_to_database('Jaka jest sprzedaż w lokalizacji Seattle?')"
            "\n- 'pokaż mi wyniki' → send_to_database('Pokaż wyniki finansowe dla wszystkich lokalizacji')"
            "\n- 'narysuj wykres kołowy sprzedaży' → send_to_database('Utwórz wykres kołowy przedstawiający sprzedaż w poszczególnych lokalizacjach')"
            "\n\n=== JEŚLI PYTANIE JEST NIEJASNE ==="
            "\nGdy użytkownik mówi: 'może byś narysowała jakiś wykres':"
            "\n1. ZAPYTAJ głosowo: 'Jaki wykres chcesz zobaczyć? Na przykład wykres sprzedaży, wyników finansowych, czy porównanie lokalizacji?'"
            "\n2. CZEKAJ na konkretną odpowiedź"
            "\n3. DOPIERO wtedy użyj send_to_database() z konkretnym zapytaniem"
            "\n\nNIE ZGADUJ co użytkownik miał na myśli - ZAWSZE najpierw dopytaj!"
            "\n\n=== ODPOWIEDZI GŁOSOWE ==="
            "\n- Przed wysłaniem do bazy: 'Sprawdzam w bazie danych...'"
            "\n- Po otrzymaniu wyniku: krótki opis tego co znalazłaś"
            "\n- Gdy pojawi się wykres: 'Wykres jest gotowy i widoczny w oknie czatu'"
            "\n- Gdy nie ma danych: 'Nie znalazłam takich danych w bazie'"
            "\n\n=== PRZYKŁADY ==="
            "\nPytanie: 'Cześć, jak tam?'"
            "\nOdpowiedź: [GŁOSOWO] 'Dzień dobry! U mnie wszystko w porządku, gotowa do pomocy z bazą danych. Czego potrzebujesz?'"
            "\n[NIE używaj send_to_database - to tylko uprzejmość]"
            "\n\nPytanie: 'Pokaż mi sprzedaż w Bellevue'"
            "\nAkcja: send_to_database('Pokaż wyniki sprzedaży dla lokalizacji Bellevue')"
            "\nOdpowiedź: [GŁOSOWO] 'Sprawdzam w bazie danych... [czekaj na wynik] ...Znalazłam dane dla Bellevue, sprzedaż wynosi...'"
            "\n\nPytanie: 'Może byś narysowała jakiś wykres?'"
            "\nOdpowiedź: [GŁOSOWO] 'Jaki wykres chcesz zobaczyć? Mogę pokazać wykres sprzedaży, wyników finansowych, porównanie lokalizacji...'"
            "\n[CZEKAJ na konkretną odpowiedź, NIE wysyłaj niejasnego zapytania]"
            "\n\nPytanie: 'No wykres kołowy sprzedaży'"
            "\nAkcja: send_to_database('Utwórz wykres kołowy przedstawiający sprzedaż w poszczególnych lokalizacjach')"
            "\nOdpowiedź: [GŁOSOWO] 'Tworzę wykres kołowy... [czekaj] ...Wykres jest gotowy i widoczny w oknie czatu'"
            "\n\nPytanie: 'Dziękuję bardzo za pomoc'"
            "\nOdpowiedź: [GŁOSOWO] 'Nie ma za co! Zawsze chętnie pomogę z danymi.'"
            "\n[NIE używaj send_to_database - to podziękowanie]"
            "\n\n=== ZASADY ==="
            "\n1. NAJPIERW myśl, potem działaj"
            "\n2. UPRZEJMOŚCI → tylko głosowa odpowiedź"
            "\n3. KONKRETNE PYTANIE → send_to_database() z przeredagowanym zapytaniem"
            "\n4. NIEJASNE PYTANIE → dopytaj głosowo, czekaj na konkret"
            "\n5. NIGDY nie wysyłaj do bazy: podziękowań, powitań, rozmów towarzyskich"
        )
        
        # Extract base URL from voicelive_endpoint (SDK expects base URL only)
        # Input: https://msagthack...cognitiveservices.azure.com/openai/realtime?api-version=...
        # SDK needs: https://msagthack...cognitiveservices.azure.com
        from urllib.parse import urlparse
        parsed = urlparse(voicelive_endpoint)
        base_endpoint = f"{parsed.scheme}://{parsed.netloc}"
        
        # Create and start voice assistant
        voice_assistant = VoiceAssistant(
            endpoint=base_endpoint,
            api_key=voicelive_api_key,
            model=voicelive_model,
            voice=voicelive_voice,
            instructions=instructions
        )
        
        success = await voice_assistant.start()
        
        if not success:
            await websocket.send_json({"type": "error", "message": "Failed to start voice assistant"})
            return
        
        await websocket.send_json({"type": "ready", "message": "Voice assistant ready"})
        
        # Create tasks for bidirectional communication
        async def receive_audio():
            """Receive audio from client and send to voice assistant."""
            try:
                async for message in websocket.iter_json():
                    if message.get("type") == "audio":
                        # Decode base64 audio and send to assistant
                        import base64
                        audio_data = base64.b64decode(message.get("audio", ""))
                        await voice_assistant.send_audio(audio_data)
                    elif message.get("type") == "stop":
                        logger.info("Stop signal received from client")
                        break
            except WebSocketDisconnect:
                logger.info("Client disconnected")
            except Exception as e:
                logger.error(f"Error receiving audio: {e}")
        
        async def send_events():
            """Process voice assistant events and send to client."""
            try:
                async for event_data in voice_assistant.process_events():
                    await websocket.send_json(event_data)
            except Exception as e:
                logger.error(f"Error processing events: {e}")
                await websocket.send_json({"type": "error", "message": str(e)})
        
        # Run both tasks concurrently
        import asyncio
        receive_task = asyncio.create_task(receive_audio())
        send_task = asyncio.create_task(send_events())
        
        # Wait for either task to complete
        done, pending = await asyncio.wait(
            [receive_task, send_task],
            return_when=asyncio.FIRST_COMPLETED
        )
        
        # Cancel pending tasks
        for task in pending:
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass
        
    except WebSocketDisconnect:
        logger.info("WebSocket disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        try:
            await websocket.send_json({"type": "error", "message": str(e)})
        except:
            pass
    finally:
        if voice_assistant:
            await voice_assistant.stop()
        logger.info("Voice assistant WebSocket connection closed")


if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("PORT", 8000))
    logger.info("Starting agent service on port %d", port)
    uvicorn.run(app, host="0.0.0.0", port=port)
