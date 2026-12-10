"""PreToolUse hook: runs BEFORE every Edit/Write. Blocks changes to protected files.

Claude Code sends the tool call as JSON on stdin, e.g.
  {"tool_name": "Edit", "tool_input": {"file_path": "/repo/pom.xml", ...}, ...}
Exit code 0 = allow. Exit code 2 = block; what we print to stderr is shown to Claude.
"""
import json
import sys
from pathlib import Path

PROTECTED = {"pom.xml", ".env"}

event = json.load(sys.stdin)
path = Path(event.get("tool_input", {}).get("file_path", ""))

if path.name in PROTECTED:
    print(f"{path.name} is protected by the project's hook. "
          "Explain the change you need in chat and let the user make it.", file=sys.stderr)
    sys.exit(2)
sys.exit(0)
