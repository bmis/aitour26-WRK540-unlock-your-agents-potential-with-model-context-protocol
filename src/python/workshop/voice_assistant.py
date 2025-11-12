"""
Voice Assistant with Azure AI Foundry GPT Realtime API
Handles audio streaming and real-time conversation with avatar support.
"""

import asyncio
import base64
import logging
import queue
import threading
from typing import Optional, Union, AsyncGenerator, Callable
from concurrent.futures import ThreadPoolExecutor

from azure.core.credentials import AzureKeyCredential, TokenCredential
from azure.ai.voicelive.aio import connect, VoiceLiveConnection

try:
    from azure.ai.voicelive.models import AvatarConfig
    AVATAR_AVAILABLE = True
except ImportError:
    AVATAR_AVAILABLE = False
    AvatarConfig = None

logger = logging.getLogger(__name__)


class AudioProcessor:
    """
    Handles real-time audio processing for voice assistant.
    Manages audio queues for capture, send, and playback.
    """

    def __init__(self, connection: VoiceLiveConnection):
        self.connection = connection
        
        # Audio configuration - PCM16, 24kHz, mono
        self.format = "pcm16"
        self.channels = 1
        self.rate = 24000
        self.chunk_size = 1024
        
        # Audio state
        self.is_capturing = False
        self.is_playing = False
        
        # Audio queues
        self.audio_queue: queue.Queue[bytes] = queue.Queue()
        self.audio_send_queue: queue.Queue[str] = queue.Queue()
        
        # Threading
        self.executor = ThreadPoolExecutor(max_workers=3)
        self.send_thread: Optional[threading.Thread] = None
        self.loop: Optional[asyncio.AbstractEventLoop] = None
        
        logger.info("AudioProcessor initialized with 24kHz PCM16 mono audio")

    async def start_capture(self):
        """Start capturing audio from WebSocket."""
        if self.is_capturing:
            return
        
        self.loop = asyncio.get_event_loop()
        self.is_capturing = True
        
        # Start audio send thread
        self.send_thread = threading.Thread(target=self._send_audio_thread)
        self.send_thread.daemon = True
        self.send_thread.start()
        
        logger.info("Started audio capture")

    def _send_audio_thread(self):
        """Audio send thread - handles async operations from sync thread."""
        while self.is_capturing:
            try:
                # Get audio data from queue (blocking with timeout)
                audio_base64 = self.audio_send_queue.get(timeout=0.1)
                
                if audio_base64 and self.is_capturing and self.loop:
                    # Schedule the async send operation in the main event loop
                    future = asyncio.run_coroutine_threadsafe(
                        self.connection.input_audio_buffer.append(audio=audio_base64),
                        self.loop
                    )
                    # Don't wait for completion to avoid blocking
                    
            except queue.Empty:
                continue
            except Exception as e:
                if self.is_capturing:
                    logger.error(f"Error sending audio: {e}")
                break

    async def queue_input_audio(self, audio_data: bytes):
        """Queue audio data for sending to VoiceLive API."""
        if self.is_capturing:
            audio_base64 = base64.b64encode(audio_data).decode("utf-8")
            self.audio_send_queue.put(audio_base64)

    async def stop_capture(self):
        """Stop capturing audio."""
        if not self.is_capturing:
            return
        
        self.is_capturing = False
        
        if self.send_thread:
            self.send_thread.join(timeout=1.0)
        
        # Clear the send queue
        while not self.audio_send_queue.empty():
            try:
                self.audio_send_queue.get_nowait()
            except queue.Empty:
                break
        
        logger.info("Stopped audio capture")

    async def start_playback(self):
        """Initialize audio playback system."""
        if self.is_playing:
            return
        
        self.is_playing = True
        logger.info("Audio playback system ready")

    async def queue_audio(self, audio_data: bytes):
        """Queue audio data for playback."""
        if self.is_playing:
            self.audio_queue.put(audio_data)

    async def get_audio_chunk(self) -> Optional[bytes]:
        """Get audio chunk from playback queue (non-blocking)."""
        try:
            return self.audio_queue.get_nowait()
        except queue.Empty:
            return None

    async def stop_playback(self):
        """Stop audio playback and clear queue."""
        if not self.is_playing:
            return
        
        self.is_playing = False
        
        # Clear the queue
        while not self.audio_queue.empty():
            try:
                self.audio_queue.get_nowait()
            except queue.Empty:
                break
        
        logger.info("Stopped audio playback")

    async def cleanup(self):
        """Clean up audio resources."""
        await self.stop_capture()
        await self.stop_playback()
        self.executor.shutdown(wait=True)
        logger.info("Audio processor cleaned up")


class VoiceAssistant:
    """Voice assistant with GPT Realtime API integration."""

    def __init__(
        self,
        endpoint: str,
        api_key: str,
        model: str,
        voice: str,
        instructions: str,
        event_callback: Optional[Callable] = None
    ):
        self.endpoint = endpoint
        self.credential = AzureKeyCredential(api_key)
        self.model = model
        self.voice = voice
        self.instructions = instructions
        self.event_callback = event_callback
        
        self.connection: Optional[VoiceLiveConnection] = None
        self.audio_processor: Optional[AudioProcessor] = None
        self.session_ready = False
        self.is_running = False

    async def start(self) -> bool:
        """Start the voice assistant session."""
        try:
            logger.info(f"Connecting to VoiceLive API with model {self.model}")
            
            # Connect to VoiceLive WebSocket API
            self.connection = await connect(
                endpoint=self.endpoint,
                credential=self.credential,
                model=self.model,
                connection_options={
                    "max_msg_size": 10 * 1024 * 1024,
                    "heartbeat": 20,
                    "timeout": 20,
                },
            ).__aenter__()
            
            # Initialize audio processor
            self.audio_processor = AudioProcessor(self.connection)
            
            # Configure session
            await self._setup_session()
            
            # Start audio systems
            await self.audio_processor.start_playback()
            await self.audio_processor.start_capture()
            
            self.is_running = True
            logger.info("Voice assistant ready!")
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to start voice assistant: {e}")
            return False

    async def _setup_session(self):
        """Configure the VoiceLive session with avatar support."""
        logger.info("Setting up voice conversation session with avatar...")
        
        # Create voice configuration as dict
        if self.voice.startswith("en-US-") or "-" in self.voice:
            voice_config = {"name": self.voice, "type": "azure-standard"}
        else:
            voice_config = self.voice
        
        # Create turn detection configuration as dict
        turn_detection_config = {
            "type": "server_vad",
            "threshold": 0.5,
            "prefix_padding_ms": 300,
            "silence_duration_ms": 500
        }
        
        # Create avatar configuration if available
        avatar_config = None
        if AVATAR_AVAILABLE and AvatarConfig:
            try:
                # Lisa - professional female avatar from Azure AI
                avatar_config = AvatarConfig(
                    character="lisa",
                    style="graceful-sitting",
                    background_color="#FFFFFF"
                )
                logger.info("Avatar configured: Lisa (graceful-sitting)")
            except Exception as e:
                logger.warning(f"Could not configure avatar: {e}")
        
        # Define tools (function calling) for Meg
        tools = [
            {
                "type": "function",
                "name": "send_to_database",
                "description": "Wysyła zapytanie do bazy danych PostgreSQL Tauron i zwraca wynik. Użyj tego narzędzia gdy użytkownik pyta o konkretne dane (sprzedaż, produkty, lokalizacje, wyniki finansowe, wykresy). NIE używaj dla uprzejmości (dzięki, cześć).",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Przeredagowane, profesjonalne zapytanie do bazy danych. Przykład: 'Jaka jest sprzedaż w lokalizacji Tauron Warszawa?' lub 'Utwórz wykres kołowy sprzedaży w poszczególnych lokalizacjach'"
                        }
                    },
                    "required": ["query"]
                }
            }
        ]
        
        # Create session configuration as dict
        session_config = {
            "modalities": ["text", "audio"],
            "instructions": self.instructions,
            "voice": voice_config,
            "input_audio_format": "pcm16",
            "output_audio_format": "pcm16",
            "turn_detection": turn_detection_config,
            "input_audio_transcription": {
                "model": "whisper-1"
            },
            "tools": tools,
            "tool_choice": "auto"
        }
        
        # Add avatar if configured
        if avatar_config:
            session_config["avatar"] = avatar_config
        
        await self.connection.session.update(session=session_config)
        logger.info("Session configuration sent with avatar support, input transcription, and send_to_database tool enabled")

    async def process_events(self) -> AsyncGenerator[dict, None]:
        """Process events from VoiceLive connection and yield them."""
        try:
            async for event in self.connection:
                event_data = await self._handle_event(event)
                if event_data:
                    yield event_data
                    
        except Exception as e:
            logger.error(f"Error processing events: {e}")
            yield {
                "type": "error",
                "message": str(e)
            }

    async def _handle_event(self, event) -> Optional[dict]:
        """Handle different types of events from VoiceLive."""
        logger.debug(f"Received event: {event.type}")
        
        event_data = {"type": event.type}
        
        if event.type == "session.updated":
            logger.info(f"Session ready: {event.session.id}")
            self.session_ready = True
            event_data["status"] = "ready"
            
        elif event.type == "input_audio_buffer.speech_started":
            logger.info("User started speaking")
            event_data["status"] = "listening"
            
            # Stop current playback (interruption handling)
            await self.audio_processor.stop_playback()
            await self.audio_processor.start_playback()
            
            try:
                await self.connection.response.cancel()
            except Exception as e:
                logger.debug(f"No response to cancel: {e}")
                
        elif event.type == "input_audio_buffer.speech_stopped":
            logger.info("User stopped speaking")
            event_data["status"] = "processing"
            
        elif event.type == "response.created":
            logger.info("Assistant response created")
            event_data["status"] = "responding"
            
        elif event.type == "response.audio.delta":
            # Stream audio response
            logger.debug("Received audio delta")
            await self.audio_processor.queue_audio(event.delta)
            event_data["audio"] = base64.b64encode(event.delta).decode("utf-8")
        
        elif event.type == "response.audio_transcript.delta":
            # Handle text transcript of audio response
            if hasattr(event, 'delta') and event.delta:
                logger.debug(f"Received transcript delta: {event.delta}")
                event_data["delta"] = event.delta
        
        elif event.type == "conversation.item.input_audio_transcription.completed":
            # Handle completed user speech transcription
            if hasattr(event, 'transcript') and event.transcript:
                logger.info(f"User speech transcribed: {event.transcript}")
                event_data["transcript"] = event.transcript
        
        elif event.type == "response.function_call_arguments.done":
            # Handle function call from Marta (send_to_database)
            if hasattr(event, 'name') and event.name == "send_to_database":
                if hasattr(event, 'arguments'):
                    import json
                    try:
                        args = json.loads(event.arguments)
                        query = args.get('query', '')
                        logger.info(f"Marta calls send_to_database: {query}")
                        # Send to frontend to inject into chat
                        event_data["type"] = "send_to_chat"
                        event_data["query"] = query
                        
                        # Send function response back to Marta
                        # Note: function_call_output requires call_id from the original function call
                        call_id = event.call_id if hasattr(event, 'call_id') else f"call_{id(event)}"
                        await self.connection.conversation.item.create(
                            type="function_call_output",
                            call_id=call_id,
                            output=json.dumps({"status": "queued", "message": "Zapytanie wysłane do bazy danych, czekam na wynik..."})
                        )
                        await self.connection.response.create()
                    except Exception as e:
                        logger.error(f"Error handling function call: {e}")
                        import traceback
                        traceback.print_exc()
        
        elif event.type == "response.avatar.delta":
            # Handle avatar video frame
            if hasattr(event, 'delta') and event.delta:
                logger.debug("Received avatar frame")
                event_data["avatar_frame"] = base64.b64encode(event.delta).decode("utf-8")
            
        elif event.type == "response.audio.done":
            logger.info("Assistant finished speaking")
            event_data["status"] = "done"
            
        elif event.type == "response.done":
            logger.info("Response complete")
            event_data["status"] = "complete"
            
        elif event.type == "error":
            logger.error(f"VoiceLive error: {event.error.message}")
            event_data["error"] = event.error.message
            
        else:
            logger.debug(f"Unhandled event type: {event.type}")
            return None
        
        return event_data

    async def send_audio(self, audio_data: bytes):
        """Send audio data to the voice assistant."""
        if self.audio_processor and self.is_running:
            await self.audio_processor.queue_input_audio(audio_data)

    async def get_output_audio(self) -> Optional[bytes]:
        """Get output audio chunk if available."""
        if self.audio_processor:
            return await self.audio_processor.get_audio_chunk()
        return None

    async def stop(self):
        """Stop the voice assistant."""
        self.is_running = False
        
        if self.audio_processor:
            await self.audio_processor.cleanup()
        
        if self.connection:
            try:
                await self.connection.__aexit__(None, None, None)
            except Exception as e:
                logger.error(f"Error closing connection: {e}")
        
        logger.info("Voice assistant stopped")
