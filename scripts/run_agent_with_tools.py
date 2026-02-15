#!/usr/bin/env python3
"""Run a Conversational AI agent with custom client-side tools.

Demonstrates how to register tools that the AI agent can invoke during
a conversation. The agent must be configured on the ElevenLabs platform
with matching tool definitions.

Usage:
    python scripts/run_agent_with_tools.py --agent-id YOUR_AGENT_ID

Example tools included:
    - get_current_time: Returns the current date and time
    - get_weather: Returns mock weather data for a given city

Environment Variables:
    ELEVENLABS_API_KEY   - Your ElevenLabs API key (required)
    ELEVENLABS_AGENT_ID  - Agent ID (alternative to --agent-id flag)
"""

import argparse
import datetime
import logging
import os
import sys

from dotenv import load_dotenv

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.conversation.session import ConversationSession

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Example tool handlers
# ---------------------------------------------------------------------------

def get_current_time(parameters: dict) -> str:
    """Return the current date and time.

    Args:
        parameters: Tool parameters (none required for this tool).

    Returns:
        A string with the current date and time.
    """
    now = datetime.datetime.now()
    return now.strftime("The current date and time is %A, %B %d, %Y at %I:%M %p.")


def get_weather(parameters: dict) -> str:
    """Return mock weather information for a city.

    In a real application, this would call a weather API.

    Args:
        parameters: Dict with optional "city" key.

    Returns:
        A string describing the weather.
    """
    city = parameters.get("city", "New York")
    return f"The weather in {city} is 72°F (22°C) and sunny with light winds."


# ---------------------------------------------------------------------------
# Callbacks
# ---------------------------------------------------------------------------

def on_agent_response(response: str) -> None:
    print(f"\n  Agent: {response}")


def on_user_transcript(transcript: str) -> None:
    print(f"\n  You:   {transcript}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--agent-id",
        default=os.getenv("ELEVENLABS_AGENT_ID"),
        help="Agent ID from the ElevenLabs platform",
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
    args = parser.parse_args()

    if not args.agent_id:
        parser.error(
            "Agent ID is required. Provide --agent-id or set ELEVENLABS_AGENT_ID."
        )

    # Register tools that match the agent's tool configuration
    tools = {
        "get_current_time": get_current_time,
        "get_weather": get_weather,
    }

    logger.info("Starting Conversational AI Agent with %d tools", len(tools))

    session = ConversationSession(
        api_key=args.api_key,
        agent_id=args.agent_id,
        requires_auth=args.requires_auth,
        tools=tools,
        on_agent_response=on_agent_response,
        on_user_transcript=on_user_transcript,
    )

    print("\n" + "=" * 50)
    print("  ElevenLabs Conversational AI Agent (with tools)")
    print("=" * 50)
    print("  Registered tools:")
    for name in tools:
        print(f"    - {name}")
    print()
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
