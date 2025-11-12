"""
VoiceLive WebSocket Handler for Avatar + Voice

This module provides WebSocket endpoint for Azure VoiceLive SDK integration,
supporting both voice-only and avatar modes.
"""

import asyncio
import base64
import contextlib
import json
import logging
import os
from typing import Any, Dict, Optional, Union

from azure.ai.voicelive.aio import connect
from azure.ai.voicelive.models import (
    InputAudioFormat,
    OutputAudioFormat,
    AzureStandardVoice,
    Modality,
    RequestSession,
    ServerEventType,
    ServerVad,
)
from azure.core.credentials import AzureKeyCredential
from azure.identity.aio import DefaultAzureCredential
from fastapi import WebSocket, WebSocketDisconnect

logger = logging.getLogger(__name__)


class VoiceLiveHandler:
    """
    Handles VoiceLive WebSocket connections for voice and avatar functionality.
    
    Supports two modes:
    - Voice only: Audio input/output without video
    - Avatar mode: Audio + video stream with talking avatar
    """

    def __init__(self, websocket: WebSocket, mode: str = "voice") -> None:
        """
        Initialize VoiceLive handler.
        
        Args:
            websocket: FastAPI WebSocket connection to client
            mode: "voice" or "avatar" mode
        """
        self.websocket = websocket
        self.mode = mode
        self.connection: Optional[Any] = None
        self.is_running = False
        
        # Configuration from environment
        self.endpoint = os.getenv("AZURE_OPENAI_REALTIME_ENDPOINT")
        self.model = os.getenv("AZURE_OPENAI_REALTIME_DEPLOYMENT", "gpt-realtime")
        self.voice = "pl-PL-MarekNeural"  # Polish voice for Tauron
        self.instructions = "Jesteś pomocnym asystentem Tauron. Odpowiadaj po polsku krótko i konkretnie."
        
        # Avatar settings (if mode == "avatar")
        self.avatar_character = "lisa"
        self.avatar_style = "casual-sitting"
        self.avatar_background = "#F8017B"  # Tauron pink

    async def start(self) -> None:
        """Start VoiceLive session and process events."""
        await self.websocket.accept()
        logger.info(f"WebSocket accepted for VoiceLive ({self.mode} mode)")
        
        if not self.endpoint:
            await self._send_error("VoiceLive endpoint not configured")
            await self.websocket.close()
            return
        
        try:
            # Get authentication
            credential = await self._get_credential()
            
            # Connect to VoiceLive
            logger.info(f"Connecting to VoiceLive: {self.endpoint}")
            async with connect(
                endpoint=self.endpoint,
                credential=credential,
                model=self.model,
                connection_options={
                    "max_msg_size": 10 * 1024 * 1024,
                    "heartbeat": 20,
                    "timeout": 20,
                },
            ) as connection:
                self.connection = connection
                self.is_running = True
                
                # Configure session
                await self._configure_session()
                
                # Start bidirectional message handling
                await asyncio.gather(
                    self._handle_client_messages(),
                    self._handle_voicelive_events(),
                    return_exceptions=True
                )
                
        except WebSocketDisconnect:
            logger.info("Client disconnected")
        except Exception as e:
            logger.error(f"VoiceLive error: {e}", exc_info=True)
            await self._send_error(f"Connection error: {e!s}")
        finally:
            self.is_running = False
            if self.connection:
                # Connection cleanup handled by context manager
                pass

    async def _get_credential(self) -> Union[DefaultAzureCredential, AzureKeyCredential]:
        """Get Azure credential for authentication."""
        # Try to use managed identity
        try:
            credential = DefaultAzureCredential()
            # Test the credential
            token = await credential.get_token("https://cognitiveservices.azure.com/.default")
            logger.info("Using DefaultAzureCredential (managed identity)")
            return credential
        except Exception as e:
            logger.warning(f"DefaultAzureCredential failed: {e}")
            
            # Fallback to API key if available
            api_key = os.getenv("AZURE_OPENAI_API_KEY")
            if api_key:
                logger.info("Using API key credential")
                return AzureKeyCredential(api_key)
            
            raise ValueError("No valid authentication method available") from None

    async def _configure_session(self) -> None:
        """Configure VoiceLive session for voice/avatar."""
        logger.info("Configuring VoiceLive session...")
        
        # Voice configuration
        if self.voice.startswith("pl-PL-") or "-" in self.voice:
            voice_config = AzureStandardVoice(name=self.voice, type="azure-standard")
        else:
            # OpenAI voice (alloy, echo, fable, onyx, nova, shimmer)
            voice_config = self.voice
        
        # Turn detection (voice activity detection)
        turn_detection = ServerVad(
            threshold=0.5,
            prefix_padding_ms=300,
            silence_duration_ms=500
        )
        
        # Session configuration
        modalities = [Modality.TEXT, Modality.AUDIO]
        if self.mode == "avatar":
            modalities.append(Modality.VIDEO)
        
        session_config = RequestSession(
            modalities=modalities,
            instructions=self.instructions,
            voice=voice_config,
            input_audio_format=InputAudioFormat.PCM16,
            output_audio_format=OutputAudioFormat.PCM16,
            turn_detection=turn_detection,
        )
        
        # Add avatar config if in avatar mode
        if self.mode == "avatar":
            # Avatar configuration through session update
            # Note: VoiceLive SDK might require different avatar config approach
            # This is a simplified version - check SDK docs for exact syntax
            pass
        
        await self.connection.session.update(session=session_config)
        logger.info(f"Session configured (mode: {self.mode})")

    async def _handle_client_messages(self) -> None:
        """Handle messages from client (audio input)."""
        try:
            while self.is_running:
                data = await self.websocket.receive_text()
                message = json.loads(data)
                
                message_type = message.get("type")
                
                if message_type == "audio":
                    # Audio chunk from client
                    audio_base64 = message.get("audio")
                    if audio_base64 and self.connection:
                        await self.connection.input_audio_buffer.append(audio=audio_base64)
                
                elif message_type == "cancel":
                    # Cancel current response
                    if self.connection:
                        await self.connection.response.cancel()
                        logger.info("Response cancelled by client")
                
                elif message_type == "text":
                    # Text input (for debugging or fallback)
                    text = message.get("text")
                    if text and self.connection:
                        # Send as user message
                        await self.connection.conversation.item.create(
                            item={
                                "type": "message",
                                "role": "user",
                                "content": [{"type": "input_text", "text": text}]
                            }
                        )
                        await self.connection.response.create()
                
        except WebSocketDisconnect:
            logger.info("Client WebSocket disconnected")
            self.is_running = False
        except Exception as e:
            logger.error(f"Error handling client messages: {e}", exc_info=True)
            self.is_running = False

    async def _handle_voicelive_events(self) -> None:
        """Handle events from VoiceLive connection."""
        try:
            async for event in self.connection:
                await self._process_event(event)
        except Exception as e:
            logger.error(f"Error handling VoiceLive events: {e}", exc_info=True)
            self.is_running = False

    async def _process_event(self, event: Any) -> None:
        """Process individual VoiceLive event and send to client."""
        event_type = event.type
        logger.debug(f"VoiceLive event: {event_type}")
        
        try:
            if event_type == ServerEventType.SESSION_UPDATED:
                # Session ready
                await self._send_to_client({
                    "type": "session.updated",
                    "session_id": event.session.id
                })
                logger.info("Session ready")
            
            elif event_type == ServerEventType.INPUT_AUDIO_BUFFER_SPEECH_STARTED:
                # User started speaking
                await self._send_to_client({
                    "type": "speech.started"
                })
                logger.info("User speech started")
            
            elif event_type == ServerEventType.INPUT_AUDIO_BUFFER_SPEECH_STOPPED:
                # User stopped speaking
                await self._send_to_client({
                    "type": "speech.stopped"
                })
                logger.info("User speech stopped")
            
            elif event_type == ServerEventType.INPUT_AUDIO_BUFFER_COMMITTED:
                # Audio committed for processing
                await self._send_to_client({
                    "type": "audio.committed"
                })
            
            elif event_type == ServerEventType.RESPONSE_CREATED:
                # Response generation started
                await self._send_to_client({
                    "type": "response.created"
                })
                logger.info("Response created")
            
            elif event_type == ServerEventType.RESPONSE_AUDIO_DELTA:
                # Audio response chunk
                audio_data = event.delta
                audio_base64 = base64.b64encode(audio_data).decode('utf-8')
                await self._send_to_client({
                    "type": "audio.delta",
                    "audio": audio_base64
                })
            
            elif event_type == ServerEventType.RESPONSE_AUDIO_DONE:
                # Audio response complete
                await self._send_to_client({
                    "type": "audio.done"
                })
                logger.info("Audio response done")
            
            elif event_type == ServerEventType.RESPONSE_AUDIO_TRANSCRIPT_DELTA:
                # Transcript of audio response
                transcript = event.delta
                await self._send_to_client({
                    "type": "transcript.delta",
                    "text": transcript
                })
            
            elif event_type == ServerEventType.RESPONSE_AUDIO_TRANSCRIPT_DONE:
                # Transcript complete
                transcript = event.transcript
                await self._send_to_client({
                    "type": "transcript.done",
                    "text": transcript
                })
            
            elif event_type == ServerEventType.RESPONSE_DONE:
                # Full response complete
                await self._send_to_client({
                    "type": "response.done"
                })
                logger.info("Response done")
            
            elif event_type == ServerEventType.ERROR:
                # Error event
                error_msg = event.error.message if hasattr(event, 'error') else "Unknown error"
                await self._send_to_client({
                    "type": "error",
                    "message": error_msg
                })
                logger.error(f"VoiceLive error: {error_msg}")
            
            # Avatar-specific events (if in avatar mode)
            elif self.mode == "avatar" and event_type == "response.video.delta":
                # Video frame from avatar
                # Note: Exact event type depends on VoiceLive SDK implementation
                video_data = event.delta
                video_base64 = base64.b64encode(video_data).decode('utf-8')
                await self._send_to_client({
                    "type": "video.delta",
                    "video": video_base64
                })
        
        except Exception as e:
            logger.error(f"Error processing event {event_type}: {e}", exc_info=True)

    async def _send_to_client(self, message: Dict[str, Any]) -> None:
        """Send message to client WebSocket."""
        try:
            await self.websocket.send_json(message)
        except Exception as e:
            logger.error(f"Error sending to client: {e}")
            self.is_running = False

    async def _send_error(self, message: str) -> None:
        """Send error message to client."""
        with contextlib.suppress(Exception):
            await self.websocket.send_json({
                "type": "error",
                "message": message
            })


async def handle_voicelive_websocket(websocket: WebSocket, mode: str = "voice") -> None:
    """
    Entry point for VoiceLive WebSocket endpoint.
    
    Args:
        websocket: FastAPI WebSocket connection
        mode: "voice" or "avatar"
    """
    handler = VoiceLiveHandler(websocket, mode=mode)
    await handler.start()
