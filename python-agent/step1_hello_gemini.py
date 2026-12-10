"""Step 1 (Gemini version): one call to the model. No tools, no loop yet.

Same two standard agent parts as the Claude version:
  1. Model        -> MODEL
  2. Instructions -> SYSTEM_PROMPT (the "system prompt")
"""
import os

from google import genai
from google.genai import types

MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash")
SYSTEM_PROMPT = "You are a friendly to-do assistant. Answer in one or two short sentences."

# Reads the API key from the GEMINI_API_KEY environment variable.
client = genai.Client()

response = client.models.generate_content(
    model=MODEL,
    contents="What can you help me with?",
    config=types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT),
)

print("Gemini:", response.text)

print("\n--- what came back ---")
print("finish_reason:", response.candidates[0].finish_reason)  # STOP = the model finished
print("input tokens:", response.usage_metadata.prompt_token_count)
print("output tokens:", response.usage_metadata.candidates_token_count)
