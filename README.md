# ElevenLabs Conversational AI Agent

> Build and run interactive, real-time voice AI agents with bidirectional audio, tool-calling, and event-driven callbacks using the ElevenLabs Python SDK.

## Overview

### What is this?

This project sets up a real-time voice conversation between a user and an AI agent powered by ElevenLabs. You speak into your microphone, your speech is streamed to the ElevenLabs orchestrator, the agent processes it through an LLM, and a synthesized voice response plays back through your speakers — all in real time over a WebSocket connection.

### Why use this?

Building a real-time voice AI agent from scratch requires handling WebSocket connections, audio streaming, interrupt detection, tool-calling dispatch, and graceful session management. This workflow packages all of that into a clean, modular structure you can run with a single command or extend with custom tools and audio interfaces.

### When to use this?

Use this workflow when you need a voice-based conversational AI application. It is well-suited for:

- **Customer service bots** — voice agents that answer questions and perform actions
- **Voice assistants** — hands-free interactive applications
- **Interactive training systems** — spoken Q&A with an AI tutor
- **Prototyping voice UX** — quickly test conversational flows with real speech

---

## Quick Start

### Prerequisites

- Python 3.10+
- A working microphone and speakers
- An [ElevenLabs](https://elevenlabs.io) account with an API key
- A pre-configured Conversational AI agent (created in the [ElevenLabs dashboard](https://elevenlabs.io/app/conversational-ai))
- **PortAudio** system library (required by PyAudio):
  - macOS: `brew install portaudio`
  - Ubuntu/Debian: `sudo apt-get install portaudio19-dev`
  - Windows: Included with the PyAudio wheel

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-elevenlabs-elevenlabs-python-conversational-ai-agent.git
cd workflow-elevenlabs-elevenlabs-python-conversational-ai-agent
pip install -r requirements.txt
```

### Configuration

Copy the example environment file and fill in your credentials:

```bash
cp .env.example .env
# Edit .env with your ELEVENLABS_API_KEY and ELEVENLABS_AGENT_ID
```

### Basic Usage

```bash
# Run with environment variables set in .env
python scripts/run_agent.py --agent-id YOUR_AGENT_ID

# Or use a config file
python scripts/run_agent.py --config config/agent_config.yaml

# With authentication (for production agents)
python scripts/run_agent.py --agent-id YOUR_AGENT_ID --requires-auth
```

Speak into your microphone and listen for the agent's response. Press **Ctrl+C** to end the session.

---

## Project Structure

```
workflow-elevenlabs-elevenlabs-python-conversational-ai-agent/
├── README.md
├── requirements.txt
├── .env.example                          # Template for environment variables
├── .gitignore
├── config/
│   └── agent_config.yaml                 # Default agent configuration
├── src/
│   ├── __init__.py
│   ├── audio/
│   │   ├── __init__.py
│   │   └── interface.py                  # Audio interface factory
│   ├── tools/
│   │   ├── __init__.py
│   │   └── client_tools.py              # Tool registration helpers
│   └── conversation/
│       ├── __init__.py
│       └── session.py                    # Session lifecycle management
├── scripts/
│   ├── run_agent.py                      # Main entry point
│   └── run_agent_with_tools.py           # Entry point with example tools
└── examples/
    └── custom_audio_interface.py          # File-based audio interface example
```

**Why this structure?** The workflow is a real-time interactive system with three distinct concerns — audio I/O, tool execution, and session lifecycle — each placed in its own module under `src/`. Entry points in `scripts/` keep usage clear. The `examples/` directory shows extension patterns without cluttering the core code.

---

## Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `ELEVENLABS_API_KEY` | Your ElevenLabs API key | Yes |
| `ELEVENLABS_AGENT_ID` | Agent ID from the ElevenLabs dashboard | Yes (or pass via CLI) |

### YAML Configuration

Edit `config/agent_config.yaml` to customize behavior:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `agent_id` | Agent identifier | `null` (use CLI or env var) |
| `requires_auth` | Use signed-URL authentication | `false` |
| `session.conversation_config_override` | Override TTS voice, LLM model, etc. | `{}` |
| `session.dynamic_variables` | Variables injected into the agent prompt | `{}` |
| `callbacks.agent_response` | Print agent text responses | `true` |
| `callbacks.user_transcript` | Print user speech transcripts | `true` |
| `callbacks.latency_measurement` | Log round-trip latency | `false` |

### CLI Flags

```bash
python scripts/run_agent.py --help
```

| Flag | Description |
|------|-------------|
| `--agent-id` | Agent ID (overrides env var and config) |
| `--api-key` | API key (overrides env var) |
| `--requires-auth` | Enable signed-URL authentication |
| `--config` | Path to YAML config file |
| `--verbose` | Enable debug-level logging |

---

## Detailed Usage

### Step-by-Step Workflow

1. **Client Initialization** — An `ElevenLabs` client is created with your API key.
2. **Audio Interface Setup** — `DefaultAudioInterface` opens the system microphone (16kHz, 16-bit PCM mono) and speakers.
3. **Client Tools Registration** (optional) — Python functions are registered as tools the agent can call mid-conversation.
4. **Session Start** — A WebSocket connection is established to the ElevenLabs orchestrator. Audio streaming begins.
5. **Real-time Conversation Loop** — Microphone audio is streamed to the server; agent audio is played back. Events (transcripts, tool calls, interruptions) are dispatched to callbacks.
6. **Session Termination** — Pressing Ctrl+C or the agent ending the session triggers graceful cleanup.

### Using Client Tools

Define tools that the agent can call during the conversation. Tool names must match those configured in the ElevenLabs agent dashboard.

```bash
python scripts/run_agent_with_tools.py --agent-id YOUR_AGENT_ID
```

To add your own tools, define a handler function and pass it to `ConversationSession`:

```python
from src.conversation.session import ConversationSession

def lookup_order(params: dict) -> str:
    order_id = params.get("order_id")
    return f"Order {order_id} is shipped and arriving Thursday."

session = ConversationSession(
    agent_id="your_agent_id",
    tools={"lookup_order": lookup_order},
    on_agent_response=lambda r: print(f"Agent: {r}"),
)
session.run_until_interrupt()
```

### Custom Audio Interface

If PyAudio doesn't suit your environment, implement the `AudioInterface` abstract class. See `examples/custom_audio_interface.py` for a file-based implementation.

---

## References

- [ElevenLabs Python SDK](https://github.com/elevenlabs/elevenlabs-python)
- [ElevenLabs Conversational AI Documentation](https://elevenlabs.io/docs/conversational-ai/overview)
- [ElevenLabs API Reference](https://elevenlabs.io/docs/api-reference)
- [PyAudio Documentation](https://people.csail.mit.edu/hubert/pyaudio/docs/)

---

## License

This project is provided as-is for educational and reference purposes. See the [ElevenLabs Terms of Service](https://elevenlabs.io/terms) for API usage terms.
