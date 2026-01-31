"""
A2UI Demo Agent - Tools Package

This package contains the tools (functions) that the LLM agent can call
to gather information and perform actions.
"""

from agent.tools.demo_tools import get_demo_info, get_component_catalog

__all__ = ["get_demo_info", "get_component_catalog"]
