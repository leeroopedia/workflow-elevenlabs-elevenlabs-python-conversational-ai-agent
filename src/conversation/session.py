"""Conversation session lifecycle management.

Orchestrates the full lifecycle of a real-time voice conversation:
  1. Initialize the ElevenLabs client
  2. Set up the audio interface
  3. Register client tools (optional)
  4. Start a WebSocket-based conversation session
  5. Run the real-time bidirectional audio loop
  6. Gracefully terminate the session

The session runs in background threads, streaming microphone audio to the
ElevenLabs orchestrator and playing synthesized agent responses through
the speakers.
"""

import logging
import signal
from typing import Any, Callable, Dict, List, Optional

from elevenlabs import ElevenLabs
from elevenlabs.conversational_ai.conversation import (
    Conversation,
    ConversationInitiationData,
    ClientTools,
)
from elevenlabs.conversational_ai.default_audio_interface import (
    DefaultAudioInterface,
)

from ..audio.interface import create_audio_interface
from ..tools.client_tools import create_client_tools

logger = logging.getLogger(__name__)


class ConversationSession:
    """Manages the full lifecycle of a conversational AI session.

    Wraps the ElevenLabs SDK Conversation class with configuration loading,
    audio setup, tool registration, and graceful shutdown handling.

    Args:
        api_key: ElevenLabs API key. If None, reads from ELEVENLABS_API_KEY env var.
        agent_id: The agent ID from the ElevenLabs platform.
        requires_auth: Whether to use signed-URL authentication.
        tools: Optional dict of sync tool handlers (name -> callable).
        async_tools: Optional dict of async tool handlers (name -> callable).
        config_override: Optional conversation config overrides.
        dynamic_variables: Optional dynamic variables for the agent prompt.
        extra_body: Optional extra body for custom LLM requests.
        on_agent_response: Callback invoked with the agent's text response.
        on_user_transcript: Callback invoked with the user's speech transcript.
        on_latency_measurement: Callback invoked with latency in milliseconds.
        on_end_session: Callback invoked when the session ends.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        agent_id: str = "",
        requires_auth: bool = False,
        tools: Optional[Dict[str, Callable[[dict], Any]]] = None,
        async_tools: Optional[Dict[str, Callable[[dict], Any]]] = None,
        config_override: Optional[dict] = None,
        dynamic_variables: Optional[dict] = None,
        extra_body: Optional[dict] = None,
        on_agent_response: Optional[Callable[[str], None]] = None,
        on_user_transcript: Optional[Callable[[str], None]] = None,
        on_latency_measurement: Optional[Callable[[int], None]] = None,
        on_end_session: Optional[Callable] = None,
    ):
        self.agent_id = agent_id
        self.requires_auth = requires_auth

        # Step 1: Initialize the ElevenLabs client
        logger.info("Initializing ElevenLabs client")
        self.client = ElevenLabs(api_key=api_key)

        # Step 2: Set up audio interface
        logger.info("Setting up audio interface")
        self.audio_interface = create_audio_interface()

        # Step 3: Register client tools
        self.client_tools: Optional[ClientTools] = None
        if tools or async_tools:
            logger.info("Registering client tools")
            self.client_tools = create_client_tools(
                tools=tools, async_tools=async_tools
            )

        # Prepare session configuration
        self.initiation_data = ConversationInitiationData(
            extra_body=extra_body or {},
            conversation_config_override=config_override or {},
            dynamic_variables=dynamic_variables or {},
        )

        # Store callbacks
        self.on_agent_response = on_agent_response
        self.on_user_transcript = on_user_transcript
        self.on_latency_measurement = on_latency_measurement
        self.on_end_session = on_end_session

        self._conversation: Optional[Conversation] = None

    def start(self) -> None:
        """Start the conversation session.

        Creates the Conversation instance and begins the WebSocket session
        in a background thread. Audio capture and playback start immediately.
        """
        if not self.agent_id:
            raise ValueError(
                "agent_id is required. Set it via --agent-id flag, "
                "ELEVENLABS_AGENT_ID env var, or config file."
            )

        logger.info("Starting conversation session with agent: %s", self.agent_id)

        # Step 4: Create and start the conversation
        self._conversation = Conversation(
            client=self.client,
            agent_id=self.agent_id,
            requires_auth=self.requires_auth,
            audio_interface=self.audio_interface,
            config=self.initiation_data,
            client_tools=self.client_tools,
            callback_agent_response=self.on_agent_response,
            callback_user_transcript=self.on_user_transcript,
            callback_latency_measurement=self.on_latency_measurement,
            callback_end_session=self.on_end_session,
        )

        self._conversation.start_session()
        logger.info("Conversation session started")

    def stop(self) -> Optional[str]:
        """Stop the conversation session and clean up resources.

        Returns:
            The conversation ID if available, else None.
        """
        if self._conversation is None:
            logger.warning("No active conversation to stop")
            return None

        logger.info("Ending conversation session")
        self._conversation.end_session()
        conversation_id = self._conversation.wait_for_session_end()
        logger.info("Session ended. Conversation ID: %s", conversation_id)
        return conversation_id

    def run_until_interrupt(self) -> Optional[str]:
        """Start the session and block until Ctrl+C or session end.

        Installs a signal handler for SIGINT to allow graceful shutdown
        when the user presses Ctrl+C.

        Returns:
            The conversation ID if available, else None.
        """
        self.start()

        try:
            # Block until the session ends on its own or user interrupts
            if self._conversation is not None:
                conversation_id = self._conversation.wait_for_session_end()
                logger.info("Session ended. Conversation ID: %s", conversation_id)
                return conversation_id
        except KeyboardInterrupt:
            logger.info("Keyboard interrupt received, stopping session")
            return self.stop()

        return None
