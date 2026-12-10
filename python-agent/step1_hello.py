"""Step 1: one call to Claude. No tools, no loop yet.

The two standard agent parts you see here:
  1. Model        -> MODEL
  2. Instructions -> SYSTEM_PROMPT (the "system prompt")
"""
import anthropic

MODEL = "claude-opus-5-5"
SYSTEM_PROMPT = "You are a friendly to-do assistant. Answer in one or two short sentences."

# Reads the API key from the ANTHROPIC_API_KEY environment variable.
client = anthropic.Anthropic()

response = client.beta.messages.create(
    model=MODEL,
    max_tokens=16000,
    system=SYSTEM_PROMPT,
    messages=[{"role": "user", "content": "What can you help me with?"}],
    output_config={"effort": "medium"},
    # If the model declines a request, the API retries it on another model.
    betas=["server-side-fallback-2026-07-01"],
    fallbacks="default",
)

# The answer is a list of "content blocks". We only print the text ones.
for block in response.content:
    if block.type == "text":
        print("Claude:", block.text)

print("\n--- what came back ---")
print("stop_reason:", response.stop_reason)   # "end_turn" = Claude finished talking
print("input tokens:", response.usage.input_tokens)
print("output tokens:", response.usage.output_tokens)
