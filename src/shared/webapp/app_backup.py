"""
Azure AI Agent Web Application

This web application creates an AI agent that can interact with a PostgreSQL database
using Model Context Protocol (MCP) tools and provides a REST API for chat.

To run: python app.py
REST API available at: http://127.0.0.1:8006
"""

import asyncio
import base64
import json
import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, AsyncGenerator, Dict

from azure.ai.agents.aio import AgentsClient
from azure.ai.agents.models import Agent, AsyncToolSet, CodeInterpreterTool, McpTool
from azure.ai.projects.aio import AIProjectClient
from azure.identity.aio import DefaultAzureCredential
from azure.monitor.opentelemetry import configure_azure_monitor
from chat_manager import ChatManager, ChatRequest
from config import Config
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, HTMLResponse, Response, StreamingResponse
from fastapi.staticfiles import StaticFiles
from opentelemetry import trace
from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor
from utilities import Utilities
import httpx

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
    "00000000-0000-0000-0000-000000000000": "Centrala",
    "f47ac10b-58cc-4372-a567-0e02b2c3d479": "Tauron Warszawa",
    "6ba7b810-9dad-11d1-80b4-00c04fd430c8": "Tauron Kraków",
    "a1b2c3d4-e5f6-7890-abcd-ef1234567890": "Tauron Wrocław",
    "d8e9f0a1-b2c3-4567-8901-234567890abc": "Tauron Poznań",
    "3b9ac9fa-cd5e-4b92-a7f2-b8c1d0e9f2a3": "Tauron Gdańsk",
    "e7f8a9b0-c1d2-3e4f-5678-90abcdef1234": "Tauron Katowice",
    "9c8b7a65-4321-fed0-9876-543210fedcba": "Tauron Łódź",
    "2f4e6d8c-1a3b-5c7e-9f0a-b2d4f6e8c0a2": "Tauron Online",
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
        error_msg = "❌ Agent initialization failed. Check your configuration."
        logger.error(error_msg)
        raise RuntimeError(error_msg)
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
    """Serve the chat interface."""
    static_file = Path(__file__).parent / "static" / "index.html"
    if static_file.exists():
        return FileResponse(static_file)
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
                    <li>/chat/stream - Chat stream (POST or GET)</li>
                    <li>/chat/clear - Clear chat (DELETE)</li>
                </ul>
            </body>
        </html>
    """
    )


@app.get("/favicon.ico")
async def favicon() -> FileResponse:
    """Serve favicon."""
    favicon_file = Path(__file__).parent / "static" / "favicon.ico"
    if favicon_file.exists():
        return FileResponse(favicon_file)
    raise HTTPException(status_code=404, detail="Favicon not found")


@app.get("/health")
async def health_check() -> Response:
    """Health check endpoint."""
    if agent_manager.is_initialized:
        # Agent is properly initialized - healthy
        return Response(status_code=200)
    # Agent is not initialized - unhealthy
    logger.warning("Health check failed: Agent manager is not initialized")
    return Response(status_code=503)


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


@app.websocket("/realtime")
async def realtime_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for Azure OpenAI Realtime API voice chat.
    Connects directly to Realtime API WebSocket.
    """
    await websocket.accept()
    logger.info("WebSocket connection established for Realtime API")
    
    realtime_endpoint = os.getenv("AZURE_OPENAI_REALTIME_ENDPOINT")
    realtime_deployment = os.getenv("AZURE_OPENAI_REALTIME_DEPLOYMENT", "gpt-realtime")
    
    if not realtime_endpoint:
        await websocket.send_json({
            "type": "error",
            "message": "Realtime endpoint not configured"
        })
        await websocket.close()
        return
    
    # Get access token using managed identity
    try:
        credential = DefaultAzureCredential()
        token = await credential.get_token("https://cognitiveservices.azure.com/.default")
        access_token = token.token
        logger.info("Successfully obtained access token for Realtime API")
    except Exception as e:
        logger.error(f"Failed to get access token: {e}")
        await websocket.send_json({
            "type": "error",
            "message": f"Authentication failed: {e!s}"
        })
        await websocket.close()
        return
    
    # Build WebSocket URL for Realtime API
    realtime_ws_url = f"{realtime_endpoint.replace('https://', 'wss://')}/openai/realtime?api-version=2024-10-01-preview&deployment={realtime_deployment}"
    
    realtime_ws = None
    
    try:
        import websockets
        
        # Connect to Azure OpenAI Realtime API WebSocket
        headers = {
            "Authorization": f"Bearer {access_token}",
            "OpenAI-Beta": "realtime=v1"
        }
        
        realtime_ws = await websockets.connect(realtime_ws_url, additional_headers=headers)
        logger.info("Connected to Azure OpenAI Realtime API WebSocket")
        
        # Send session configuration
        await realtime_ws.send(json.dumps({
            "type": "session.update",
            "session": {
                "modalities": ["text", "audio"],
                "instructions": "Jesteś pomocnym asystentem Tauron. Odpowiadaj po polsku krótko i konkretnie.",
                "voice": "alloy",
                "input_audio_format": "pcm16",
                "output_audio_format": "pcm16",
                "input_audio_transcription": {
                    "model": "whisper-1"
                },
                "turn_detection": {
                    "type": "server_vad",
                    "threshold": 0.5,
                    "prefix_padding_ms": 300,
                    "silence_duration_ms": 500
                }
            }
        }))
        
        async def forward_from_client():
            """Forward messages from client to Realtime API"""
            try:
                while True:
                    data = await websocket.receive_text()
                    message = json.loads(data)
                    
                    if message.get("type") == "audio":
                        # Forward audio chunk to Realtime API
                        audio_data = message.get("audio")
                        await realtime_ws.send(json.dumps({
                            "type": "input_audio_buffer.append",
                            "audio": audio_data
                        }))
            except WebSocketDisconnect:
                logger.info("Client disconnected")
            except Exception as e:
                logger.error(f"Error forwarding from client: {e}")
        
        async def forward_to_client():
            """Forward events from Realtime API to client"""
            try:
                async for message in realtime_ws:
                    event = json.loads(message)
                    event_type = event.get("type")
                    
                    logger.debug(f"Realtime API event: {event_type}")
                    
                    # Forward relevant events to client
                    if event_type == "conversation.item.input_audio_transcription.completed":
                        # User speech transcription
                        transcript = event.get("transcript", "")
                        await websocket.send_json({
                            "type": "transcript",
                            "text": transcript
                        })
                    elif event_type == "response.audio_transcript.delta":
                        # Agent response transcript (streaming)
                        delta = event.get("delta", "")
                        await websocket.send_json({
                            "type": "response_delta",
                            "text": delta
                        })
                    elif event_type == "response.audio_transcript.done":
                        # Agent response transcript (complete)
                        transcript = event.get("transcript", "")
                        await websocket.send_json({
                            "type": "response",
                            "text": transcript
                        })
                    elif event_type == "response.audio.delta":
                        # Audio response chunk for playback
                        audio = event.get("delta", "")
                        await websocket.send_json({
                            "type": "audio_response",
                            "audio": audio
                        })
                    elif event_type == "error":
                        error_msg = event.get("error", {}).get("message", "Unknown error")
                        logger.error(f"Realtime API error: {error_msg}")
                        await websocket.send_json({
                            "type": "error",
                            "message": error_msg
                        })
                    elif event_type == "session.created":
                        logger.info("Realtime API session created")
                        await websocket.send_json({
                            "type": "ready",
                            "message": "Połączono - możesz mówić"
                        })
            except Exception as e:
                logger.error(f"Error forwarding to client: {e}")
        
        # Run bidirectional forwarding
        await asyncio.gather(
            forward_from_client(),
            forward_to_client()
        )
    
    except Exception as e:
        logger.error(f"Realtime WebSocket error: {e}")
        try:
            await websocket.send_json({
                "type": "error",
                "message": str(e)
            })
        except:
            pass
    finally:
        if realtime_ws:
            await realtime_ws.close()
        try:
            await websocket.close()
        except:
            pass
        logger.info("WebSocket connection closed")


@app.websocket("/voicelive")
async def voicelive_voice_endpoint(websocket: WebSocket) -> None:
    """
    WebSocket endpoint for VoiceLive voice-only mode.
    Uses Azure VoiceLive SDK for real-time voice conversation.
    """
    from voicelive_handler import handle_voicelive_websocket
    await handle_voicelive_websocket(websocket, mode="voice")


@app.websocket("/voicelive/avatar")
async def voicelive_avatar_endpoint(websocket: WebSocket) -> None:
    """
    WebSocket endpoint for VoiceLive avatar mode.
    Uses Azure VoiceLive SDK for real-time voice + video avatar.
    """
    from voicelive_handler import handle_voicelive_websocket
    await handle_voicelive_websocket(websocket, mode="avatar")


if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("PORT", 8006))
    logger.info("Starting agent service on port %d", port)
    uvicorn.run(app, host="127.0.0.1", port=port)
