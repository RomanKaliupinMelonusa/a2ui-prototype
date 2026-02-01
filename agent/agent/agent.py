"""
A2UI Demo Agent - LLM Agent

This module implements the LLM agent that processes user queries and generates
A2UI responses. It uses the Google Agent Development Kit (ADK) with LiteLLM
for multi-provider LLM support.

Key Components:
- **LlmAgent**: Google ADK agent with tools and system prompt
- **Runner**: Manages agent sessions and execution
- **Tools**: Functions the agent can call to gather information

The agent supports two modes:
- UI Mode: Generates A2UI JSON for rich, interactive responses
- Text Mode: Generates plain text responses for basic clients
"""

import logging
import os
from collections.abc import AsyncIterable
from typing import Any

from google.adk.agents.llm_agent import LlmAgent
from google.adk.artifacts import InMemoryArtifactService
from google.adk.memory.in_memory_memory_service import InMemoryMemoryService
from google.adk.models.lite_llm import LiteLlm
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from agent.prompts.system_prompt import get_text_prompt, get_ui_prompt
from agent.tools.demo_tools import get_demo_info, get_component_catalog
from agent.tools.wikipedia_tools import (
    search_wikipedia,
    get_article_summary,
    get_article_sections,
    get_wikipedia_answer,
)

logger = logging.getLogger(__name__)


class DemoAgent:
    """
    A2UI Demo Agent - Demonstrates the A2UI protocol with LLM integration.

    This agent:
    1. Receives user queries via the A2A protocol
    2. Processes them with an LLM (Gemini, GPT-4, Claude, etc.)
    3. Uses tools to gather information about A2UI
    4. Generates rich A2UI responses for interactive rendering
    """

    SUPPORTED_CONTENT_TYPES = ["text", "text/plain"]

    def __init__(self, base_url: str, use_ui: bool = False):
        """
        Initialize the demo agent.

        Args:
            base_url: The base URL where the agent is hosted
            use_ui: Whether to generate A2UI responses (True) or plain text (False)
        """
        self.base_url = base_url
        self.use_ui = use_ui
        self._agent = self._build_agent()
        self._user_id = "demo_user"

        # Create the ADK runner with in-memory services
        self._runner = Runner(
            app_name=self._agent.name,
            agent=self._agent,
            artifact_service=InMemoryArtifactService(),
            session_service=InMemorySessionService(),
            memory_service=InMemoryMemoryService(),
        )

    def _build_agent(self) -> LlmAgent:
        """
        Build the LLM agent with appropriate prompt and tools.

        Returns:
            Configured LlmAgent instance
        """
        # Get the LLM model from environment (supports any LiteLLM-compatible model)
        model_name = os.getenv("LITELLM_MODEL", "gemini/gemini-2.5-flash")
        logger.info(f"Using LLM model: {model_name}")

        # Select prompt based on UI mode
        if self.use_ui:
            instruction = get_ui_prompt()
        else:
            instruction = get_text_prompt()

        return LlmAgent(
            model=LiteLlm(model=model_name),
            name="a2ui_demo_agent",
            description="A demo agent that explains A2UI, generates interactive UI responses, and can browse Wikipedia",
            instruction=instruction,
            tools=[
                get_demo_info,
                get_component_catalog,
                get_wikipedia_answer,  # Primary tool for Wikipedia questions
                search_wikipedia,
                get_article_summary,
                get_article_sections,
            ],
        )

    def get_processing_message(self) -> str:
        """Return a message to show while processing."""
        return "Generating response..."

    async def stream(self, query: str, session_id: str) -> AsyncIterable[dict[str, Any]]:
        """
        Stream the agent's response to a query.

        This method:
        1. Gets or creates a session for the conversation
        2. Sends the query to the LLM agent
        3. Yields intermediate updates and the final response

        Args:
            query: The user's question or action
            session_id: Unique identifier for the conversation session

        Yields:
            Dict with 'is_task_complete', 'content' or 'updates' keys
        """
        # Store base_url in session state for tools to access
        session_state = {"base_url": self.base_url}

        # Get or create session
        session = await self._runner.session_service.get_session(
            app_name=self._agent.name,
            user_id=self._user_id,
            session_id=session_id,
        )

        if session is None:
            session = await self._runner.session_service.create_session(
                app_name=self._agent.name,
                user_id=self._user_id,
                state=session_state,
                session_id=session_id,
            )
        elif "base_url" not in session.state:
            session.state["base_url"] = self.base_url

        # Create the user message
        message = types.Content(
            role="user",
            parts=[types.Part.from_text(text=query)],
        )

        logger.info(f"Processing query: {query[:100]}...")

        # Run the agent and stream responses
        async for event in self._runner.run_async(
            user_id=self._user_id,
            session_id=session.id,
            new_message=message,
        ):
            if event.is_final_response():
                # Extract the final response text
                if event.content and event.content.parts:
                    content = "\n".join(
                        p.text for p in event.content.parts if p.text
                    )
                    # Log the first 500 chars of the response for debugging
                    logger.info(f"LLM final response (first 500 chars): {content[:500]}...")
                    yield {"is_task_complete": True, "content": content}
                else:
                    yield {"is_task_complete": True, "content": "No response generated."}
            else:
                # Yield intermediate status
                yield {
                    "is_task_complete": False,
                    "updates": self.get_processing_message(),
                }
