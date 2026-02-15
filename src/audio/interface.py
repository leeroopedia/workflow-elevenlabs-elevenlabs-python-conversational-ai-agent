"""Audio interface setup for the Conversational AI agent.

Provides factory functions for creating audio interfaces that handle
microphone input capture and speaker output playback. The default
implementation uses PyAudio for cross-platform desktop audio I/O.

Audio format: 16-bit PCM mono at 16kHz (required by ElevenLabs ConvAI).
"""

import logging
from typing import Optional

from elevenlabs.conversational_ai.default_audio_interface import (
    DefaultAudioInterface,
)

logger = logging.getLogger(__name__)


def create_audio_interface(
    input_device_index: Optional[int] = None,
) -> DefaultAudioInterface:
    """Create a DefaultAudioInterface for microphone/speaker I/O.

    The DefaultAudioInterface uses PyAudio to capture audio from the
    system microphone and play agent responses through the speakers.

    Audio specs:
        - Input: 16-bit PCM mono, 16kHz, 250ms chunks (4000 samples)
        - Output: 16-bit PCM mono, 16kHz, 62.5ms chunks (1000 samples)

    Args:
        input_device_index: Optional PyAudio device index for the input
            microphone. If None, uses the system default input device.

    Returns:
        A DefaultAudioInterface instance ready for use with a Conversation.

    Raises:
        ImportError: If pyaudio is not installed.
    """
    logger.info("Initializing default audio interface (PyAudio)")
    interface = DefaultAudioInterface()
    logger.info("Audio interface created successfully")
    return interface
