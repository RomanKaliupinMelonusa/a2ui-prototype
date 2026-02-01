"""
A2UI Demo Agent - Agent Executor

The Agent Executor is the bridge between the A2A protocol and the LLM agent.
It handles:

1. **Request Parsing**: Extracts user input from A2A message parts
2. **UI Event Handling**: Processes button clicks and other UI actions
3. **A2UI Detection**: Checks if the client supports A2UI extension
4. **Response Formatting**: Parses LLM output and creates A2UI parts

The executor implements the A2A `AgentExecutor` interface, which the
`DefaultRequestHandler` uses to process incoming requests.
"""

import json
import logging
import re

from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.server.tasks import TaskUpdater
from a2a.types import (
    DataPart,
    Part,
    TaskState,
    TextPart,
)
from a2a.utils import (
    new_agent_parts_message,
    new_agent_text_message,
    new_task,
)
from a2ui.extension.a2ui_extension import create_a2ui_part, try_activate_a2ui_extension

from agent.agent import DemoAgent

logger = logging.getLogger(__name__)


def _sanitize_json_string(json_str: str) -> str:
    """
    Sanitize a JSON string to fix common LLM generation issues.

    Removes control characters that cause "Invalid control character" errors.
    """
    if not json_str:
        return json_str

    # Remove control characters (0x00-0x1F except valid JSON escapes, and 0x7F-0x9F)
    # JSON only allows: \b \f \n \r \t inside strings, but raw control chars are invalid
    # We need to be careful not to break valid escape sequences

    # First, remove truly problematic control characters that appear raw (not escaped)
    # These cause "Invalid control character" JSON parse errors
    result = []
    i = 0
    while i < len(json_str):
        char = json_str[i]
        code = ord(char)

        # Check for control characters
        if code < 0x20 or (0x7f <= code <= 0x9f):
            # Replace with space (or nothing for truly invisible ones)
            if code in (0x09, 0x0a, 0x0d):  # tab, newline, carriage return - valid in JSON if escaped
                # But if they appear raw inside a string value, they're invalid
                # However, outside strings they might be formatting - replace with space
                result.append(' ')
            else:
                # Other control chars - just remove
                result.append(' ')
        elif char == '\u2028' or char == '\u2029':
            # Unicode line/paragraph separators - invalid in JSON strings
            result.append(' ')
        else:
            result.append(char)
        i += 1

    sanitized = ''.join(result)

    # Collapse multiple spaces (but be careful inside strings)
    # This is a simple approach - just collapse obvious patterns
    sanitized = re.sub(r'  +', ' ', sanitized)

    return sanitized


class DemoAgentExecutor(AgentExecutor):
    """
    Executor for the A2UI Demo Agent.

    This executor maintains two agent instances:
    - ui_agent: Returns A2UI JSON responses for rich UI rendering
    - text_agent: Returns plain text responses for clients without A2UI support
    """

    def __init__(self, base_url: str):
        """
        Initialize the executor with both UI and text agents.

        Args:
            base_url: The base URL where the agent is hosted (used for image URLs)
        """
        self.ui_agent = DemoAgent(base_url=base_url, use_ui=True)
        self.text_agent = DemoAgent(base_url=base_url, use_ui=False)

    async def execute(
        self,
        context: RequestContext,
        event_queue: EventQueue,
    ) -> None:
        """
        Execute an A2A request and produce A2UI responses.

        This method:
        1. Checks if the client supports A2UI
        2. Parses the incoming message for text or UI events
        3. Routes to the appropriate agent (UI or text)
        4. Streams the response back to the client
        """
        query = ""
        ui_event_part = None
        action = None

        # Check if A2UI extension is requested and supported
        logger.info(f"Client requested extensions: {context.requested_extensions}")
        use_ui = try_activate_a2ui_extension(context)

        # Select the appropriate agent based on A2UI support
        if use_ui:
            agent = self.ui_agent
            logger.info("A2UI extension active - using UI agent")
        else:
            agent = self.text_agent
            logger.info("A2UI extension not active - using text agent")

        # Parse incoming message parts
        if context.message and context.message.parts:
            logger.info(f"Processing {len(context.message.parts)} message parts")

            for i, part in enumerate(context.message.parts):
                if isinstance(part.root, DataPart):
                    # Check for A2UI user action (button click, form submit, etc.)
                    if "userAction" in part.root.data:
                        logger.info(f"Part {i}: A2UI user action detected")
                        ui_event_part = part.root.data["userAction"]
                    else:
                        logger.info(f"Part {i}: DataPart with data: {part.root.data}")
                elif isinstance(part.root, TextPart):
                    logger.info(f"Part {i}: TextPart: {part.root.text[:100]}...")

        # Handle UI events (button clicks, etc.)
        if ui_event_part:
            logger.info(f"Processing UI event: {ui_event_part}")
            action = ui_event_part.get("name")
            ctx = ui_event_part.get("context", {})

            # Route different actions to appropriate queries
            if action == "learn_more":
                topic = ctx.get("topic", "A2UI")
                query = f"LEARN_MORE: Provide detailed information about {topic}"
            elif action == "show_components":
                query = "ACTION: Show me all available A2UI components with examples"
            elif action == "show_data_binding":
                query = "ACTION: Explain A2UI data binding with an example"
            # Wikipedia actions
            elif action == "search_wikipedia":
                search_query = ctx.get("query", "")
                query = f"WIKIPEDIA_SEARCH: Search Wikipedia for '{search_query}' and show the results as a list"
            elif action == "view_alternative":
                # User selected an alternative article from the relevance check
                article_title = ctx.get("title", "")
                query = f"WIKIPEDIA_ANSWER: Get a comprehensive answer about '{article_title}' using get_wikipedia_answer tool"
            elif action == "open_article":
                # Legacy action - redirect to comprehensive answer
                article_title = ctx.get("title", "")
                query = f"WIKIPEDIA_ANSWER: Get a comprehensive answer about '{article_title}' using get_wikipedia_answer tool"
            elif action == "read_full_article":
                # Legacy action - redirect to comprehensive answer
                article_title = ctx.get("title", "")
                query = f"WIKIPEDIA_ANSWER: Get a comprehensive answer about '{article_title}' using get_wikipedia_answer tool"
            elif action == "open_external_link":
                # External link action - just acknowledge
                url = ctx.get("url", "")
                query = f"The user wants to open an external link: {url}. Acknowledge and provide the link."
            elif action == "select_section":
                section = ctx.get("section", "")
                article = ctx.get("article", "")
                query = f"WIKIPEDIA_SECTION: Show section '{section}' of the Wikipedia article '{article}'"
            else:
                # Generic action handling
                query = f"User triggered action: {action} with context: {ctx}"
        else:
            # No UI event - get text input from user
            query = context.get_user_input()

        logger.info(f"Final query for LLM: '{query}'")

        # Get or create task for tracking
        task = context.current_task
        if not task:
            task = new_task(context.message)
            await event_queue.enqueue_event(task)

        updater = TaskUpdater(event_queue, task.id, task.context_id)

        # Stream the agent response
        try:
            async for item in agent.stream(query, task.context_id):
                is_complete = item["is_task_complete"]

                if not is_complete:
                    # Send intermediate status update
                    await updater.update_status(
                        TaskState.working,
                        new_agent_text_message(item["updates"], task.context_id, task.id),
                    )
                    continue

                # Process final response
                content = item["content"]
                final_parts = self._parse_response(content, use_ui)

                # Determine final state based on action
                final_state = TaskState.completed if action else TaskState.input_required

                await updater.update_status(
                    final_state,
                    new_agent_parts_message(final_parts, task.context_id, task.id),
                    final=True,
                )

        except Exception as e:
            logger.error(f"Agent execution error: {e}")
            # Return error as A2UI surface if UI is enabled
            if use_ui:
                error_parts = self._create_error_surface(str(e))
            else:
                error_parts = [Part(root=TextPart(text=f"Error: {e}"))]

            await updater.update_status(
                TaskState.completed,
                new_agent_parts_message(error_parts, task.context_id, task.id),
                final=True,
            )

    def _parse_response(self, content: str, use_ui: bool) -> list[Part]:
        """
        Parse the LLM response into A2A message parts.

        For UI responses, the content is expected in format:
        "Conversational text\n---a2ui_JSON---\n[{...A2UI messages...}]"
        """
        parts: list[Part] = []

        if not use_ui or "---a2ui_JSON---" not in content:
            # Plain text response
            parts.append(Part(root=TextPart(text=content.strip())))
            return parts

        # Split response into text and JSON parts
        logger.info("Parsing A2UI response with delimiter")
        text_content, json_string = content.split("---a2ui_JSON---", 1)

        # Log the first 200 chars of JSON for debugging
        logger.info(f"A2UI JSON preview (first 200 chars): {json_string.strip()[:200]}...")

        # Add text part if present
        if text_content.strip():
            parts.append(Part(root=TextPart(text=text_content.strip())))

        # Parse and add A2UI parts
        if json_string.strip():
            try:
                # Clean up JSON (remove markdown code fences if present)
                json_cleaned = (
                    json_string.strip()
                    .lstrip("```json")
                    .lstrip("```")
                    .rstrip("```")
                    .strip()
                )

                if not json_cleaned or json_cleaned == "[]":
                    logger.info("Empty A2UI JSON - no UI parts to add")
                    return parts

                # Sanitize to fix control character issues from LLM output
                json_cleaned = _sanitize_json_string(json_cleaned)

                json_data = json.loads(json_cleaned)

                # Handle both single object and array of messages
                if isinstance(json_data, list):
                    logger.info(f"Creating {len(json_data)} A2UI parts")
                    for message in json_data:
                        parts.append(create_a2ui_part(message))
                else:
                    logger.info("Creating single A2UI part")
                    parts.append(create_a2ui_part(json_data))

            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse A2UI JSON: {e}")
                # Log the problematic area for debugging
                if hasattr(e, 'pos') and e.pos:
                    start = max(0, e.pos - 100)
                    end = min(len(json_cleaned), e.pos + 100)
                    logger.error(f"JSON error context: ...{json_cleaned[start:end]}...")
                # Fall back to including the raw text
                parts.append(Part(root=TextPart(text=json_string.strip())))

        # Ensure we have at least one part
        if not parts:
            parts.append(Part(root=TextPart(text="OK")))

        return parts

    def _create_error_surface(self, error_message: str) -> list[Part]:
        """Create an A2UI surface displaying an error message."""
        error_ui = [
            {
                "beginRendering": {
                    "surfaceId": "error-surface",
                    "root": "error-card",
                }
            },
            {
                "surfaceUpdate": {
                    "surfaceId": "error-surface",
                    "components": [
                        {
                            "id": "error-card",
                            "component": {"Card": {"child": "error-column"}},
                        },
                        {
                            "id": "error-column",
                            "component": {
                                "Column": {
                                    "children": {"explicitList": ["error-icon", "error-title", "error-text"]},
                                    "alignment": "center",
                                }
                            },
                        },
                        {
                            "id": "error-icon",
                            "component": {
                                "Icon": {"name": {"literalString": "error"}, "color": "#ea4335"}
                            },
                        },
                        {
                            "id": "error-title",
                            "component": {
                                "Text": {"usageHint": "h2", "text": {"literalString": "Something went wrong"}}
                            },
                        },
                        {
                            "id": "error-text",
                            "component": {
                                "Text": {"text": {"literalString": error_message}}
                            },
                        },
                    ],
                }
            },
        ]

        return [create_a2ui_part(msg) for msg in error_ui]

    async def cancel(
        self,
        context: RequestContext,
        event_queue: EventQueue,
    ) -> None:
        """
        Cancel an ongoing task.

        This method is called when the client requests to cancel a task.
        For this demo agent, we simply acknowledge the cancellation.
        """
        logger.info(f"Cancel requested for context: {context}")
        # No specific cleanup needed for this demo agent
        pass
