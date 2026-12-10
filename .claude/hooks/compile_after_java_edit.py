"""PostToolUse hook: runs AFTER every Edit/Write. If a .java file changed, compile.

A compile error is reported back to Claude (exit code 2 + stderr), so it sees the
mistake right away and fixes it, instead of finding out later in the test run.
"""
import json
import os
import subprocess
import sys

event = json.load(sys.stdin)
path = event.get("tool_input", {}).get("file_path", "")
if not path.endswith(".java"):
    sys.exit(0)

project = os.environ.get("CLAUDE_PROJECT_DIR", ".")
result = subprocess.run(["mvn", "-q", "compile"], cwd=project, capture_output=True, text=True)
if result.returncode != 0:
    errors = list(dict.fromkeys(l for l in result.stdout.splitlines() if "ERROR" in l))[:10]
    print("mvn compile failed after editing " + os.path.basename(path) + ":\n" + "\n".join(errors), file=sys.stderr)
    sys.exit(2)
sys.exit(0)
