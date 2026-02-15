#!/usr/bin/env python3
"""Run an ElevenLabs Conversational AI agent session.

Starts a real-time voice conversation with an ElevenLabs agent.
Speak into your microphone and hear the agent's responses through
your speakers. Press Ctrl+C to end the session.

Usage:
    python scripts/run_agent.py --agent-id YOUR_AGENT_ID
    python scripts/run_agent.py --agent-id YOUR_AGENT_ID --requires-auth
    python scripts/run_agent.py --config config/agent_config.yaml

Environment Variables:
    ELEVENLABS_API_KEY   - Your ElevenLabs API key (required)
    ELEVENLABS_AGENT_ID  - Agent ID (alternative to --agent-id flag)
"""

import argparse
import logging
import os
import sys

from dotenv import load_dotenv

# Add project root to path so we can import src/
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.conversation.session import ConversationSession

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def on_agent_response(response: str) -> None:
    """Print the agent's text response."""
    print(f"\n  Agent: {response}")


def on_user_transcript(transcript: str) -> None:
    """Print the user's transcribed speech."""
    print(f"\n  You:   {transcript}")


def on_latency(latency_ms: int) -> None:
    """Log latency measurements."""
    logger.debug("Latency: %d ms", latency_ms)


def load_yaml_config(config_path: str) -> dict:
    """Load configuration from a YAML file.

    Args:
        config_path: Path to the YAML configuration file.

    Returns:
        Parsed configuration dictionary.
    """
    import yaml

    with open(config_path, "r") as f:
        return yaml.safe_load(f) or {}


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--agent-id",
        default=os.getenv("ELEVENLABS_AGENT_ID"),
        help="Agent ID from the ElevenLabs platform (default: ELEVENLABS_AGENT_ID env var)",
    )
    parser.add_argument(
        "--api-key",
        default=None,
        help="ElevenLabs API key (default: ELEVENLABS_API_KEY env var)",
    )
    parser.add_argument(
        "--requires-auth",
        action="store_true",
        help="Use signed-URL authentication for the agent",
    )
    parser.add_argument(
        "--config",
        default=None,
        help="Path to a YAML config file (e.g., config/agent_config.yaml)",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable debug-level logging",
    )
    args = parser.parse_args()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    # Merge config file with CLI args (CLI takes precedence)
    config = {}
    if args.config:
        config = load_yaml_config(args.config)

    agent_id = args.agent_id or config.get("agent_id")
    if not agent_id:
        parser.error(
            "Agent ID is required. Provide --agent-id, set ELEVENLABS_AGENT_ID, "
            "or specify it in a config file with --config."
        )

    requires_auth = args.requires_auth or config.get("requires_auth", False)
    session_config = config.get("session", {})

    # Determine which callbacks to enable
    callback_config = config.get("callbacks", {})
    agent_response_cb = on_agent_response if callback_config.get("agent_response", True) else None
    user_transcript_cb = on_user_transcript if callback_config.get("user_transcript", True) else None
    latency_cb = on_latency if callback_config.get("latency_measurement", False) else None

    logger.info("Starting Conversational AI Agent")
    logger.info("Agent ID: %s", agent_id)
    logger.info("Auth required: %s", requires_auth)

    session = ConversationSession(
        api_key=args.api_key,
        agent_id=agent_id,
        requires_auth=requires_auth,
        config_override=session_config.get("conversation_config_override"),
        dynamic_variables=session_config.get("dynamic_variables"),
        extra_body=session_config.get("extra_body"),
        on_agent_response=agent_response_cb,
        on_user_transcript=user_transcript_cb,
        on_latency_measurement=latency_cb,
    )

    print("\n" + "=" * 50)
    print("  ElevenLabs Conversational AI Agent")
    print("=" * 50)
    print("  Speak into your microphone to talk to the agent.")
    print("  Press Ctrl+C to end the session.")
    print("=" * 50 + "\n")

    conversation_id = session.run_until_interrupt()

    print("\n" + "=" * 50)
    if conversation_id:
        print(f"  Session ended. Conversation ID: {conversation_id}")
    else:
        print("  Session ended.")
    print("=" * 50 + "\n")


if __name__ == "__main__":
    main()
