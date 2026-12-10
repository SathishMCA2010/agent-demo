"""Step 2: give the model tools, and see it ASK for one.

New standard part: 3. Tools.
We send the tool menu with the question. The model does not answer in text;
it replies with a function call: "please run add_todo with title=...".
We only print the request here. Step 3 actually runs it.
"""
from gemini_common import MODEL, make_client, tool_config

client = make_client()

response = client.models.generate_content(
    model=MODEL,
    contents="Add 'buy milk' to my list.",
    config=tool_config(),
)

if response.function_calls:
    for call in response.function_calls:
        print(f"The model asks to run: {call.name}({dict(call.args)})")
    print("\nNothing ran yet. The model can only ASK. Our code decides whether to run it.")
else:
    print("The model answered without a tool:", response.text)
