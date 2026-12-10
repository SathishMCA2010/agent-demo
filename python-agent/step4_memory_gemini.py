"""Step 4: memory. Two different kinds.

Short-term memory = the conversation (`contents`).
    Step 3 threw it away after one request. Here we KEEP it between your
    messages, so you can say "now mark it done" and the agent knows what "it" is.

Long-term memory = a file (todos.json).
    The to-do list is saved after every tool call and loaded at start,
    so it survives quitting the program. The conversation does not.

Type your messages; an empty line or "exit" quits.
"""
from pathlib import Path

from google.genai import types

from gemini_common import MODEL, make_client, tool_config
from todo_tools import TODOS, TOOL_FUNCTIONS, load_todos, save_todos

MAX_STEPS = 10
TODO_FILE = Path(__file__).with_name("todos.json")

client = make_client()
config = tool_config()


def run_turn(contents: list) -> str:
    """The Step 3 loop, unchanged, but working on a conversation that is passed in."""
    for step in range(1, MAX_STEPS + 1):
        response = client.models.generate_content(model=MODEL, contents=contents, config=config)
        calls = response.function_calls or []
        tokens = response.usage_metadata.prompt_token_count if response.usage_metadata else "?"

        if not calls:
            contents.append(response.candidates[0].content)  # keep the answer too: it is part of the memory
            print(f"   (context sent: {len(contents) - 1} entries, {tokens} input tokens)")
            return response.text

        contents.append(response.candidates[0].content)
        results = []
        for call in calls:
            args = dict(call.args or {})
            func = TOOL_FUNCTIONS.get(call.name)
            result = func(**args) if func else {"error": f"Unknown tool {call.name}"}
            print(f"   [tool] {call.name}({args}) -> {result}")
            results.append(types.Part.from_function_response(name=call.name, response={"result": result}))
        contents.append(types.Content(role="user", parts=results))
        save_todos(TODO_FILE)  # long-term memory: write the list to disk after every change
    return f"Stopped after {MAX_STEPS} steps."


load_todos(TODO_FILE)
print(f"Loaded {len(TODOS)} to-do(s) from {TODO_FILE.name}. Type 'exit' to quit.\n")

contents: list = []  # created ONCE, outside the chat loop, so it lives across your messages

while True:
    try:
        user_text = input("You: ").strip()
    except EOFError:
        break
    if user_text.lower() in ("", "exit", "quit"):
        break
    contents.append(types.Content(role="user", parts=[types.Part.from_text(text=user_text)]))
    print("Agent:", run_turn(contents), "\n")

print(f"Bye. {len(TODOS)} to-do(s) saved in {TODO_FILE.name}; the conversation is forgotten.")
