"""Agent implementation."""

import os
from typing import List

from pydantic_ai import Agent, RunContext

from src.config import settings
from src.storage import storage

# Set API Key for Pydantic AI
os.environ["GOOGLE_API_KEY"] = settings.google_api_key

# Define the Agent
reflection_agent = Agent(
    "gemini-flash-lite-latest",
    system_prompt=(
        "You are 'Bot', a friendly and thoughtful personal reflection assistant. "
        "Your goal is to help the user reflect on their day or week by asking insightful, "
        "context-aware questions. You should sound human, casual, but supportive. "
        "Use the context provided to make connections between past and present events. "
        "When the user answers, acknowledge their response and ask a relevant follow-up "
        "or move to the next topic if appropriate. "
        "Do not be robotic. Be curious."
    ),
    deps_type=None,
)


@reflection_agent.tool
async def retrieve_knowledge(ctx: RunContext, query: str) -> List[str]:
    """Retrieves relevant context from past reflections (local markdown files).

    Use this to find out what the user planned or experienced in the past.
    """
    return storage.search(query)


# Example usage function (to be called by the bot)
async def chat_with_agent(user_message: str, history: List[dict] = None) -> str:
    """Function to chat with agent."""
    # Note: Pydantic AI manages history internally if we use the same agent instance/context
    # But for a stateless bot handler, we might need to pass history or manage it.
    # For now, let's assume a simple turn-based interaction or we'll need to persist conversation state.

    # In a real implementation, we would load the conversation history from a DB/File
    # and pass it to the agent. Pydantic AI supports this via `result.new_messages()`.

    result = await reflection_agent.run(user_message)
    return result.output
