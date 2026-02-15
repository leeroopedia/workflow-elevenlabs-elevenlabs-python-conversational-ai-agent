"""Example: Implementing a custom audio interface.

Shows how to create a custom AudioInterface for environments where
PyAudio is unavailable (e.g., server-side, embedded systems, or
custom hardware).

The AudioInterface abstract class requires four methods:
    - start(input_callback): Begin capturing audio, calling input_callback
      with 16-bit PCM mono 16kHz chunks.
    - stop(): Stop capturing and clean up resources.
    - output(audio): Buffer and play agent audio (non-blocking).
    - interrupt(): Clear buffered audio on user interruption.
"""

import logging
import queue
import threading
from typing import Callable

from elevenlabs.conversational_ai.conversation import AudioInterface

logger = logging.getLogger(__name__)


class FileAudioInterface(AudioInterface):
    """Audio interface that reads from a WAV file and writes output to a file.

    Useful for testing or batch processing without a microphone/speaker.
    Input audio must be 16-bit PCM mono at 16kHz.

    Args:
        input_wav_path: Path to a WAV file to use as microphone input.
        output_wav_path: Path to write the agent's audio responses.
    """

    CHUNK_SIZE = 4000  # 250ms at 16kHz, 16-bit mono = 8000 bytes

    def __init__(self, input_wav_path: str, output_wav_path: str):
        self.input_wav_path = input_wav_path
        self.output_wav_path = output_wav_path
        self._output_chunks: list[bytes] = []
        self._output_queue: queue.Queue[bytes] = queue.Queue()
        self._should_stop = threading.Event()
        self._input_thread: threading.Thread | None = None
        self._output_thread: threading.Thread | None = None

    def start(self, input_callback: Callable[[bytes], None]) -> None:
        """Start reading audio from the input file and streaming it."""
        import wave

        self._input_callback = input_callback

        # Start a thread to read the input WAV and feed chunks
        def _read_input():
            with wave.open(self.input_wav_path, "rb") as wf:
                assert wf.getnchannels() == 1, "Input must be mono"
                assert wf.getsampwidth() == 2, "Input must be 16-bit"
                assert wf.getframerate() == 16000, "Input must be 16kHz"

                while not self._should_stop.is_set():
                    data = wf.readframes(self.CHUNK_SIZE)
                    if not data:
                        break
                    input_callback(data)
                    # Simulate real-time pacing
                    self._should_stop.wait(timeout=0.25)

        self._input_thread = threading.Thread(target=_read_input, daemon=True)
        self._input_thread.start()

        # Start a thread to collect output audio
        def _write_output():
            while not self._should_stop.is_set():
                try:
                    chunk = self._output_queue.get(timeout=0.25)
                    self._output_chunks.append(chunk)
                except queue.Empty:
                    pass

        self._output_thread = threading.Thread(target=_write_output, daemon=True)
        self._output_thread.start()

        logger.info("FileAudioInterface started (input=%s)", self.input_wav_path)

    def stop(self) -> None:
        """Stop processing and write collected output to a WAV file."""
        import wave

        self._should_stop.set()
        if self._input_thread:
            self._input_thread.join()
        if self._output_thread:
            self._output_thread.join()

        # Write output audio
        if self._output_chunks:
            with wave.open(self.output_wav_path, "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(16000)
                wf.writeframes(b"".join(self._output_chunks))
            logger.info("Agent audio written to %s", self.output_wav_path)
        else:
            logger.info("No agent audio output collected")

    def output(self, audio: bytes) -> None:
        """Buffer agent audio for writing to the output file."""
        self._output_queue.put(audio)

    def interrupt(self) -> None:
        """Clear buffered audio on interruption."""
        try:
            while True:
                self._output_queue.get_nowait()
        except queue.Empty:
            pass
