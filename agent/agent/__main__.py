"""
A2UI Demo Agent - Entry Point

This module sets up and runs the A2A server that hosts the demo agent.
It demonstrates the complete A2UI flow:

1. **Server Setup**: Creates an A2A-compliant HTTP server with CORS
2. **Agent Card**: Defines the agent's capabilities and skills
3. **A2UI Extension**: Enables the A2UI protocol for rich UI responses
4. **Request Handling**: Routes requests to the agent executor

Usage:
    python -m agent [--host HOST] [--port PORT]

Environment Variables:
    LITELLM_MODEL: The LLM model to use (default: gemini/gemini-2.5-flash)
    GOOGLE_API_KEY: API key for Google Gemini models
"""

import logging
import os

import click
from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import AgentCapabilities, AgentCard, AgentSkill
from a2ui.extension.a2ui_extension import get_a2ui_agent_extension
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware

from agent.agent import DemoAgent
from agent.agent_executor import DemoAgentExecutor

# Load environment variables from .env file
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MissingAPIKeyError(Exception):
    """Raised when required API key is not configured."""
    pass


@click.command()
@click.option("--host", default="localhost", help="Host to bind the server to")
@click.option("--port", default=10002, help="Port to run the server on")
def main(host: str, port: int):
    """
    Start the A2UI Demo Agent server.

    This agent demonstrates the A2UI protocol by:
    - Accepting user queries via the A2A protocol
    - Processing queries with an LLM (via LiteLLM)
    - Using tools to gather information
    - Generating A2UI responses with rich, interactive UIs
    """
    try:
        # Validate API key configuration
        if not os.getenv("GOOGLE_GENAI_USE_VERTEXAI") == "TRUE":
            if not os.getenv("GOOGLE_API_KEY") and not os.getenv("GEMINI_API_KEY"):
                raise MissingAPIKeyError(
                    "GOOGLE_API_KEY environment variable not set. "
                    "Please copy .env.example to .env and add your API key."
                )

        # Define agent capabilities with A2UI extension enabled
        capabilities = AgentCapabilities(
            streaming=True,
            extensions=[get_a2ui_agent_extension()],
        )

        # Define agent skills - what this agent can do
        skill = AgentSkill(
            id="demo_info",
            name="Demo Information",
            description="Provides information about A2UI and demonstrates the protocol with interactive UI components.",
            tags=["demo", "a2ui", "information", "tutorial"],
            examples=[
                "Tell me about A2UI",
                "What components are available?",
                "Show me a demo card",
                "Explain data binding",
            ],
        )

        base_url = f"http://{host}:{port}"

        # Create the agent card - metadata about this agent
        agent_card = AgentCard(
            name="A2UI Demo Agent",
            description="An interactive demo agent that showcases the A2UI protocol. "
                       "Ask questions about A2UI and receive rich, interactive UI responses.",
            url=base_url,
            version="1.0.0",
            default_input_modes=DemoAgent.SUPPORTED_CONTENT_TYPES,
            default_output_modes=DemoAgent.SUPPORTED_CONTENT_TYPES,
            capabilities=capabilities,
            skills=[skill],
        )

        # Create the agent executor (handles request processing)
        agent_executor = DemoAgentExecutor(base_url=base_url)

        # Create the request handler
        request_handler = DefaultRequestHandler(
            agent_executor=agent_executor,
            task_store=InMemoryTaskStore(),
        )

        # Build the Starlette application
        server = A2AStarletteApplication(
            agent_card=agent_card,
            http_handler=request_handler,
        )
        app = server.build()

        # Add CORS middleware for cross-origin requests from the Angular frontend
        app.add_middleware(
            CORSMiddleware,
            allow_origin_regex=r"http://localhost:\d+",
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

        logger.info(f"🚀 A2UI Demo Agent starting at {base_url}")
        logger.info(f"📖 Agent card available at {base_url}/.well-known/agent.json")
        logger.info(f"🔌 A2A endpoint: POST {base_url}/")

        # Run the server
        import uvicorn
        uvicorn.run(app, host=host, port=port)

    except MissingAPIKeyError as e:
        logger.error(f"❌ Configuration Error: {e}")
        exit(1)
    except Exception as e:
        logger.error(f"❌ Server Error: {e}")
        raise


if __name__ == "__main__":
    main()
