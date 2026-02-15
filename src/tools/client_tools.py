"""Client-side tool registration for the Conversational AI agent.

Tools are Python functions that the AI agent can invoke during a conversation.
For example, a "get_weather" tool lets the agent fetch live weather data
when a user asks about the forecast.

Tools run in a dedicated event loop to avoid blocking the main conversation
thread. Both synchronous and asynchronous handlers are supported.
"""

import asyncio
import logging
from typing import Any, Awaitable, Callable, Dict, List, Optional, Tuple, Union

from elevenlabs.conversational_ai.conversation import ClientTools

logger = logging.getLogger(__name__)


def create_client_tools(
    tools: Optional[Dict[str, Callable[[dict], Any]]] = None,
    async_tools: Optional[Dict[str, Callable[[dict], Awaitable[Any]]]] = None,
    loop: Optional[asyncio.AbstractEventLoop] = None,
) -> ClientTools:
    """Create and populate a ClientTools instance with registered handlers.

    Args:
        tools: Dictionary mapping tool names to synchronous handler functions.
            Each handler receives a dict of parameters and returns a result string.
        async_tools: Dictionary mapping tool names to async handler functions.
            Each handler receives a dict of parameters and returns a result string.
        loop: Optional custom asyncio event loop for tool execution.

    Returns:
        A configured ClientTools instance with all tools registered.

    Example:
        >>> def get_weather(params: dict) -> str:
        ...     city = params.get("city", "New York")
        ...     return f"Weather in {city}: 72°F, sunny"
        ...
        >>> client_tools = create_client_tools(
        ...     tools={"get_weather": get_weather}
        ... )
    """
    client_tools = ClientTools(loop=loop)

    if tools:
        for name, handler in tools.items():
            register_tool(client_tools, name, handler, is_async=False)

    if async_tools:
        for name, handler in async_tools.items():
            register_tool(client_tools, name, handler, is_async=True)

    tool_count = len(tools or {}) + len(async_tools or {})
    logger.info("Registered %d client tool(s)", tool_count)
    return client_tools


def register_tool(
    client_tools: ClientTools,
    tool_name: str,
    handler: Union[Callable[[dict], Any], Callable[[dict], Awaitable[Any]]],
    is_async: bool = False,
) -> None:
    """Register a single tool on an existing ClientTools instance.

    Args:
        client_tools: The ClientTools instance to register the tool on.
        tool_name: Unique identifier for the tool (must match the tool name
            configured in the ElevenLabs agent dashboard).
        handler: Function implementing the tool's logic. Receives a dict
            of parameters and should return a result string.
        is_async: Set to True if the handler is an async function.

    Raises:
        ValueError: If the handler is not callable or the tool name is
            already registered.
    """
    client_tools.register(tool_name, handler, is_async=is_async)
    logger.info("Registered tool: %s (async=%s)", tool_name, is_async)
