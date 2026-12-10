"""Shared Gemini setup for the lesson scripts."""
import os
import sys

from google import genai
from google.genai import types

from todo_tools import TOOL_SCHEMAS

MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash")

SYSTEM_PROMPT = (
    "You are a to-do assistant. Use the tools to read and change the list; "
    "never guess what is on it. Reply briefly."
)


def make_client() -> genai.Client:
    if not os.environ.get("GEMINI_API_KEY"):
        sys.exit("GEMINI_API_KEY is empty. Set it in your environment, then run again.")
    return genai.Client()


def tool_config(schemas=None, system_prompt=None) -> types.GenerateContentConfig:
    """Bundle the system prompt + tool menu. Later steps pass their own schemas/prompt."""
    schemas = TOOL_SCHEMAS if schemas is None else schemas
    return types.GenerateContentConfig(
        system_instruction=system_prompt or SYSTEM_PROMPT,
        tools=[types.Tool(function_declarations=[
            types.FunctionDeclaration(
                name=t["name"],
                description=t["description"],
                parameters_json_schema=t["parameters"],
            )
            for t in schemas
        ])] if schemas else None,
        # The SDK can run tools for you automatically. We turn that off,
        # because writing the loop ourselves is the whole point of the lesson.
        automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
    )
