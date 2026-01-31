"""
A2UI Demo Agent - Prompts Package

This package contains the system prompts and examples used to instruct
the LLM on how to generate A2UI responses.
"""

from agent.prompts.system_prompt import get_ui_prompt, get_text_prompt

__all__ = ["get_ui_prompt", "get_text_prompt"]
