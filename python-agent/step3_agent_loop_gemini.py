"""Step 3: the agent loop. This is the heart of every agent.

    think -> act -> look -> repeat
    1. Send the conversation + tool menu to the model   (think)
    2. If it asks for tools, run them                    (act)
    3. Add the results to the conversation               (look)
    4. Repeat until it answers in plain text             (done)

New standard parts: 4. Context (the `contents` list) and 5. The loop.
"""
import sys

from google.genai import types

from gemini_common import MODEL, make_client, tool_config
from todo_tools import TOOL_FUNCTIONS

MAX_STEPS = 10  # safety limit, so a confused model can't loop forever

client = make_client()
config = tool_config()

user_request = " ".join(sys.argv[1:]) or "Add 'buy milk' and 'call mom', mark the first one done, then show my list."
print(f"You: {user_request}\n")

# The context: the whole conversation, resent on every call.
contents = [types.Content(role="user", parts=[types.Part.from_text(text=user_request)])]

for step in range(1, MAX_STEPS + 1):
    response = client.models.generate_content(model=MODEL, contents=contents, config=config)  # think
    calls = response.function_calls or []

    if not calls:  # no tool requests: the model is done
        print(f"\nAgent: {response.text}")
        break

    contents.append(response.candidates[0].content)  # keep the model's request in the context

    results = []
    for call in calls:  # act
        args = dict(call.args or {})
        func = TOOL_FUNCTIONS.get(call.name)
        result = func(**args) if func else {"error": f"Unknown tool {call.name}"}
        print(f"[step {step}] {call.name}({args}) -> {result}")
        results.append(types.Part.from_function_response(name=call.name, response={"result": result}))

    contents.append(types.Content(role="user", parts=results))  # look: results go back in
else:
    print(f"Stopped after {MAX_STEPS} steps.")

print(f"\n(The conversation sent on the last call had {len(contents)} entries.)")
