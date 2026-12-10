"""The agent loop from Step 3, packaged as one reusable function (used from Step 5).

Steps 3 and 4 wrote the loop out in full so you could read it.
Steps 5-7 all need the same loop, so it lives here once, with two additions:

  before_tool(name, args) -> None or a result dict
      Runs BEFORE each tool. Return None to allow it, or a dict to block it
      (that dict is sent to the model instead of running the tool).
      This is how permissions and hooks work.

  after_tool(name, args, result)
      Runs AFTER each tool, e.g. to log or save.
"""
from google.genai import types


def run_agent(client, model, config, contents, tools,
              before_tool=None, after_tool=None, max_steps=10, label="tool"):
    """Run think -> act -> look until the model answers in text. Returns the answer."""
    for _ in range(max_steps):
        response = client.models.generate_content(model=model, contents=contents, config=config)  # think
        contents.append(response.candidates[0].content)          # keep what the model said or asked
        calls = response.function_calls or []
        if not calls:
            return response.text                                  # done: plain-text answer

        results = []
        for call in calls:                                        # act
            name, args = call.name, dict(call.args or {})
            blocked = before_tool(name, args) if before_tool else None
            if blocked is not None:
                result = blocked
            elif name in tools:
                result = tools[name](**args)
            else:
                result = {"error": f"Unknown tool {name}"}
            print(f"   [{label}] {name}({args}) -> {result}")
            if after_tool:
                after_tool(name, args, result)
            results.append(types.Part.from_function_response(name=name, response={"result": result}))
        contents.append(types.Content(role="user", parts=results))  # look
    return f"Stopped after {max_steps} steps."


def user_message(text: str) -> types.Content:
    return types.Content(role="user", parts=[types.Part.from_text(text=text)])
