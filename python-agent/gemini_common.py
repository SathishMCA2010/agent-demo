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


def tool_config() -> types.GenerateContentConfig:
    return types.GenerateContentConfig(
        system_instruction=SYSTEM_PROMPT,
        tools=[types.Tool(function_declarations=[
            types.FunctionDeclaration(
                name=t["name"],
                description=t["description"],
                parameters_json_schema=t["parameters"],
            )
            for t in TOOL_SCHEMAS
        ])],
        # The SDK can run tools for you automatically. We turn that off,
        # because writing the loop ourselves is the whole point of the lesson.
        automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
    )
