"""Step 7: compaction. Keep a long chat from growing forever.

Step 4's memory resends the WHOLE conversation every time, so each message
costs more, and one day it will not fit in the context window.

Here, when the conversation gets longer than COMPACT_AT entries, we:
  1. cut it into OLD part + RECENT part (the last KEEP_RECENT messages you typed)
  2. ask the model (no tools) to SUMMARISE the old part, keeping facts and ids
  3. replace the old part with that summary

The agent keeps the gist and the recent detail, and the context shrinks.
This is what Claude Code's autocompact does.
"""
from pathlib import Path

from google.genai import types

from agent_core import run_agent, user_message
from gemini_common import MODEL, make_client, tool_config
from todo_tools import TODOS, TOOL_FUNCTIONS, load_todos, save_todos

COMPACT_AT = 12   # entries; small on purpose so you see it happen quickly
KEEP_RECENT = 2   # how many of your latest messages to keep word for word
TODO_FILE = Path(__file__).with_name("todos.json")

client = make_client()
config = tool_config()
summary_config = types.GenerateContentConfig(
    system_instruction="Summarise this conversation in a few lines. Keep every fact, "
                       "to-do id and decision. Leave out greetings and filler."
)


def as_text(contents) -> str:
    """Turn the conversation into plain text, so the summariser can read it."""
    lines = []
    for c in contents:
        for p in c.parts or []:
            if p.text:
                lines.append(f"{c.role}: {p.text}")
            elif p.function_call:
                lines.append(f"{c.role} called {p.function_call.name}({dict(p.function_call.args or {})})")
            elif p.function_response:
                lines.append(f"tool result: {p.function_response.response}")
    return "\n".join(lines)


def is_typed_message(c) -> bool:
    """A message YOU typed (not a tool result). Safe places to cut the conversation."""
    return c.role == "user" and any(p.text for p in c.parts or [])


def compact(contents) -> None:
    starts = [i for i, c in enumerate(contents) if is_typed_message(c)]
    if len(starts) <= KEEP_RECENT:
        return
    cut = starts[-KEEP_RECENT]  # never cut between a tool request and its result
    old, recent = contents[:cut], contents[cut:]
    summary = client.models.generate_content(model=MODEL, contents=as_text(old), config=summary_config).text
    contents[:] = [
        user_message(f"Summary of our earlier conversation:\n{summary}"),
        types.Content(role="model", parts=[types.Part.from_text(text="Understood.")]),
        *recent,
    ]
    print(f"   [compact] {len(old)} old entries -> 1 summary. Now {len(contents)} entries.")
    print(f"   [compact] summary: {summary}")


load_todos(TODO_FILE)
print(f"Loaded {len(TODOS)} to-do(s). Chat a while; compaction starts after {COMPACT_AT} entries.\n")

contents = []
while True:
    try:
        text = input("You: ").strip()
    except EOFError:
        break
    if text.lower() in ("", "exit", "quit"):
        break
    contents.append(user_message(text))
    if len(contents) > COMPACT_AT:
        compact(contents)
    answer = run_agent(client, MODEL, config, contents, TOOL_FUNCTIONS, after_tool=lambda *a: save_todos(TODO_FILE))
    print(f"Agent: {answer}\n   (context: {len(contents)} entries)\n")
