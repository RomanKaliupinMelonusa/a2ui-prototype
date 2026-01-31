"""
A2UI Demo Agent - Demo Tools

This module provides tools that the LLM agent can call to gather information
about A2UI. Tools are Python functions that the agent invokes during
query processing.

Each tool:
1. Receives parameters from the LLM
2. Has access to `ToolContext` for session state
3. Returns data that the LLM uses to generate its response

These tools demonstrate how to integrate external data sources with
an A2UI agent. In a real application, tools might call APIs, databases,
or other services.
"""

import json
import logging
from google.adk.tools.tool_context import ToolContext

logger = logging.getLogger(__name__)


def get_demo_info(topic: str, tool_context: ToolContext) -> str:
    """
    Get information about A2UI concepts.

    Call this tool to retrieve detailed information about A2UI topics
    such as the protocol, components, data binding, or architecture.

    Args:
        topic: The topic to get information about (e.g., "A2UI", "components", "data binding")
        tool_context: ADK tool context with session state (automatically injected)

    Returns:
        JSON string containing information about the requested topic
    """
    logger.info(f"--- TOOL CALLED: get_demo_info ---")
    logger.info(f"  - Topic: {topic}")

    # Get base_url from session state if available
    base_url = tool_context.state.get("base_url", "http://localhost:10002")
    logger.info(f"  - Base URL: {base_url}")

    # Demo information about A2UI concepts
    topics = {
        "a2ui": {
            "title": "A2UI (Agent-to-UI) Protocol",
            "description": "A2UI is a protocol that enables AI agents to generate rich, interactive user interfaces. Instead of returning plain text, agents can return structured UI specifications that clients render dynamically.",
            "features": [
                "Dynamic UI generation from LLM responses",
                "Interactive components (buttons, forms, lists)",
                "Data binding for reactive updates",
                "Cross-platform rendering (web, mobile)",
                "Extensible component catalog",
            ],
            "use_cases": [
                "Conversational AI with rich responses",
                "Agent-driven dashboards",
                "Interactive tutorials and guides",
                "Dynamic form generation",
            ],
        },
        "components": {
            "title": "A2UI Component Catalog",
            "description": "A2UI provides a standard set of UI components that agents can use to build interfaces. Each component has specific properties and can be composed together.",
            "components": [
                {"name": "Text", "description": "Display text with optional formatting (h1-h5, body, caption)"},
                {"name": "Button", "description": "Interactive button that triggers actions"},
                {"name": "Card", "description": "Container for grouping related content"},
                {"name": "Column", "description": "Vertical layout container"},
                {"name": "Row", "description": "Horizontal layout container"},
                {"name": "List", "description": "Display collections with templates"},
                {"name": "Image", "description": "Display images with various fit modes"},
                {"name": "Icon", "description": "Material Symbols icons"},
                {"name": "TextField", "description": "Text input field"},
                {"name": "Divider", "description": "Visual separator"},
            ],
        },
        "data_binding": {
            "title": "A2UI Data Binding",
            "description": "Data binding connects UI components to a data model using JSON Pointer paths. When the data model updates, the UI automatically reflects the changes.",
            "concepts": [
                {"term": "Literal Values", "example": '{"literalString": "Hello World"}'},
                {"term": "Path References", "example": '{"path": "/user/name"}'},
                {"term": "Data Model", "example": '{"key": "name", "valueString": "John"}'},
                {"term": "Templates", "example": "List items bound to arrays via /items path"},
            ],
            "benefits": [
                "Separation of UI structure and data",
                "Efficient updates without full re-render",
                "Dynamic content from tool responses",
            ],
        },
        "architecture": {
            "title": "A2UI Architecture",
            "description": "A2UI follows a client-server architecture where the agent generates UI specifications and the client renders them.",
            "layers": [
                {"name": "Agent (Backend)", "role": "LLM with tools, generates A2UI JSON"},
                {"name": "Transport", "role": "A2A protocol over HTTP/SSE"},
                {"name": "Client (Frontend)", "role": "Parses A2UI messages, manages surfaces"},
                {"name": "Renderer", "role": "Converts A2UI specs to native components"},
            ],
        },
    }

    # Normalize topic for lookup
    topic_key = topic.lower().replace(" ", "_").replace("-", "_")

    # Find matching topic
    result = None
    for key, value in topics.items():
        if key in topic_key or topic_key in key:
            result = value
            break

    if not result:
        # Default to A2UI overview if topic not found
        result = {
            "title": f"Information about {topic}",
            "description": f"Here's what I know about {topic} in the context of A2UI.",
            "suggestion": "Try asking about: A2UI, components, data binding, or architecture",
        }

    return json.dumps(result)


def get_component_catalog(tool_context: ToolContext) -> str:
    """
    Get the complete A2UI component catalog with examples.

    Call this tool to retrieve detailed information about all available
    A2UI components, including their properties and usage examples.

    Args:
        tool_context: ADK tool context with session state (automatically injected)

    Returns:
        JSON string containing the component catalog
    """
    logger.info("--- TOOL CALLED: get_component_catalog ---")

    catalog = {
        "layout_components": [
            {
                "name": "Column",
                "description": "Arranges children vertically",
                "properties": ["children", "alignment", "distribution"],
                "example": '{"Column": {"children": {"explicitList": ["child1", "child2"]}}}'
            },
            {
                "name": "Row",
                "description": "Arranges children horizontally",
                "properties": ["children", "alignment", "distribution"],
                "example": '{"Row": {"children": {"explicitList": ["left", "right"]}}}'
            },
            {
                "name": "Card",
                "description": "Container with styling (padding, shadow, border)",
                "properties": ["child"],
                "example": '{"Card": {"child": "cardContent"}}'
            },
        ],
        "display_components": [
            {
                "name": "Text",
                "description": "Displays text with optional formatting",
                "properties": ["text", "usageHint"],
                "usage_hints": ["h1", "h2", "h3", "h4", "h5", "body", "caption"],
                "example": '{"Text": {"text": {"literalString": "Hello"}, "usageHint": "h1"}}'
            },
            {
                "name": "Image",
                "description": "Displays an image",
                "properties": ["url", "fit", "usageHint"],
                "example": '{"Image": {"url": {"literalString": "https://example.com/img.jpg"}, "fit": "cover"}}'
            },
            {
                "name": "Icon",
                "description": "Displays a Material Symbol icon",
                "properties": ["name", "size", "color"],
                "example": '{"Icon": {"name": {"literalString": "check_circle"}}}'
            },
        ],
        "interactive_components": [
            {
                "name": "Button",
                "description": "Clickable button that triggers actions",
                "properties": ["child", "action", "primary"],
                "example": '{"Button": {"child": "buttonText", "action": {"name": "submit"}}}'
            },
            {
                "name": "TextField",
                "description": "Text input field",
                "properties": ["label", "placeholder", "binding"],
                "example": '{"TextField": {"label": {"literalString": "Name"}}}'
            },
        ],
        "collection_components": [
            {
                "name": "List",
                "description": "Displays a collection of items using templates",
                "properties": ["children", "direction"],
                "example": '{"List": {"children": {"template": {"componentId": "itemTemplate", "dataBinding": "/items"}}}}'
            },
        ],
    }

    return json.dumps(catalog)
