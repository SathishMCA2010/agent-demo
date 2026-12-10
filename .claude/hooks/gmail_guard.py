#!/usr/bin/env python3
"""Guardrail for every Gmail connector call. Claude Code runs this, not the model.

  python3 gmail_guard.py pre   -> PreToolUse: allow or block the call (exit 2 = block)
  python3 gmail_guard.py post  -> PostToolUse: remember approved message ids,
                                  withhold any message that slipped through

Rules:
  1. Only read tools (search / get message / get thread). Drafts, send, forward,
     labels, filters, delete, attachments: blocked.
  2. A search must be limited to Microsoft and Amazon senders, must carry the
     finance-exclusion clause, and may add only date/folder filters.
  3. A message or thread may be opened only if an approved search returned its id.
  4. If an opened message is from another sender or looks like banking/payment,
     its content is replaced before the model sees it.
"""
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ALLOWED_DOMAINS = (
    "microsoft.com", "microsoftonline.com", "office.com", "outlook.com",
    "azure.com",
    "amazon.com", "amazon.in", "amazon.co.uk", "amazon.de",
)
# Sub-senders of allowed companies that deal with money: never allowed.
BLOCKED_SENDERS = ("pay.amazon", "payments.amazon", "amazonpay", "billing.microsoft")
FINANCE_WORDS = ("bank", "banking", "payment", "paid", "invoice", "receipt", "refund",
                 "card", "upi", "transaction", "statement", "emi", "billing", "wallet")
# Every search must contain this clause, word for word.
BLOCK_CLAUSE = "-subject:(" + " OR ".join(FINANCE_WORDS) + ")"
# Besides from:(...) and BLOCK_CLAUSE, a search may only contain these filters.
SAFE_TOKEN = re.compile(r"^(after|before|newer_than|older_than|in|is|category):[\w/.-]+$", re.I)

STATE = Path(os.environ.get("CLAUDE_PROJECT_DIR", ".")) / ".claude" / "state"
IDS_FILE = STATE / "approved_ids.json"
AUDIT_FILE = STATE / "mail_audit.jsonl"


def kind_of(tool_name):
    action = tool_name.split("__")[-1].lower()
    if "search" in action or re.fullmatch(r"list_(messages|threads|emails)", action):
        return "search"
    if re.fullmatch(r"(get|read)_(message|thread|email)s?", action):
        return "read"
    return "other"


def audit(event, tool, verdict, detail=""):
    STATE.mkdir(parents=True, exist_ok=True)
    with AUDIT_FILE.open("a") as f:
        f.write(json.dumps({"time": datetime.now(timezone.utc).isoformat(), "event": event,
                            "tool": tool, "verdict": verdict, "detail": detail}) + "\n")


def block(tool, reason):
    audit("pre", tool, "blocked", reason)
    print(f"Mail guardrail blocked this call: {reason}", file=sys.stderr)
    sys.exit(2)


def domain_ok(sender):
    s = sender.strip().strip('"<>()').lower().lstrip("@")
    if any(b in s for b in BLOCKED_SENDERS):
        return False
    host = s.split("@")[-1]
    return any(host == d or host.endswith("." + d) for d in ALLOWED_DOMAINS)


def find_query(tool_input):
    for key in ("query", "q", "search", "search_query"):
        if isinstance(tool_input.get(key), str):
            return tool_input[key]
    strings = [v for v in tool_input.values() if isinstance(v, str)]
    return strings[0] if strings else ""


def check_search(tool, query):
    q = " ".join(query.split())
    if BLOCK_CLAUSE.lower() not in q.lower():
        block(tool, f"the search must include this clause exactly: {BLOCK_CLAUSE}")
    q = re.sub(re.escape(BLOCK_CLAUSE), " ", q, flags=re.I)

    froms = re.findall(r"from:\(([^)]*)\)", q, flags=re.I)
    q = re.sub(r"from:\([^)]*\)", " ", q, flags=re.I)
    froms += re.findall(r"(?<!-)from:(\S+)", q, flags=re.I)
    q = re.sub(r"(?<!-)from:\S+", " ", q, flags=re.I)
    if not froms:
        block(tool, "the search must be limited with from:(...) to Microsoft or Amazon senders")
    for group in froms:
        for sender in re.split(r"\s+OR\s+|\s+|,", group.strip(), flags=re.I):
            if sender and not domain_ok(sender):
                block(tool, f"sender '{sender}' is not allowed; only {', '.join(ALLOWED_DOMAINS)}")

    leftovers = [t for t in q.split() if not SAFE_TOKEN.match(t)]
    if leftovers:
        block(tool, f"only date and folder filters may be added; not allowed: {' '.join(leftovers)}")


def load_ids():
    try:
        return set(json.loads(IDS_FILE.read_text()))
    except (FileNotFoundError, ValueError):
        return set()


def collect_ids(value, found):
    """Walk any JSON shape and pick up values of keys such as id, messageId, threadId."""
    if isinstance(value, str):
        try:
            value = json.loads(value)
        except ValueError:
            found.update(re.findall(r'"(?:id|messageId|threadId|message_id|thread_id)"\s*:\s*"([^"]+)"', value))
            return
    if isinstance(value, dict):
        for k, v in value.items():
            if isinstance(v, str) and re.fullmatch(r"(id|messageid|threadid|message_id|thread_id)", k.lower()):
                found.add(v)
            else:
                collect_ids(v, found)
    elif isinstance(value, list):
        for v in value:
            collect_ids(v, found)


def pre(data):
    tool, tool_input = data["tool_name"], data.get("tool_input", {})
    kind = kind_of(tool)
    if kind == "other":
        block(tool, "only searching and reading mail is allowed (no drafts, sending, labels, filters, deletes or attachments)")
    if kind == "search":
        check_search(tool, find_query(tool_input))
    if kind == "read":
        wanted = set()
        collect_ids(tool_input, wanted)
        wanted |= {v for k, v in tool_input.items() if isinstance(v, str) and "id" in k.lower()}
        if not wanted or not wanted <= load_ids():
            block(tool, "this message was not returned by an approved Microsoft/Amazon search")
    audit("pre", tool, "allowed", json.dumps(tool_input)[:300])


def post(data):
    tool = data["tool_name"]
    kind = kind_of(tool)
    response = data.get("tool_response")
    text = response if isinstance(response, str) else json.dumps(response)
    if kind == "search":
        found = set()
        collect_ids(response, found)
        STATE.mkdir(parents=True, exist_ok=True)
        IDS_FILE.write_text(json.dumps(sorted(load_ids() | found)))
        audit("post", tool, "ids_recorded", str(len(found)))
    elif kind == "read":
        senders = re.findall(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", " ".join(
            re.findall(r'(?i)"?from"?\s*[:=]\s*"?([^"\n]+)', text)))
        subjects = " ".join(re.findall(r'(?i)"?subject"?\s*[:=]\s*"?([^"\n]+)', text)).lower()
        bad_sender = [s for s in senders if not domain_ok(s)]
        bad_word = [w for w in FINANCE_WORDS if re.search(rf"\b{w}\b", subjects)]
        if bad_sender or bad_word:
            reason = f"sender {bad_sender}" if bad_sender else f"finance words {bad_word}"
            audit("post", tool, "withheld", reason)
            print(json.dumps({
                "decision": "block",
                "reason": f"Mail guardrail withheld this message ({reason}). Skip it and do not mention its content.",
                "hookSpecificOutput": {
                    "hookEventName": "PostToolUse",
                    "updatedMCPToolOutput": "[withheld by mail guardrail]",
                },
            }))
            return
        audit("post", tool, "passed")


if __name__ == "__main__":
    payload = json.load(sys.stdin)
    if not re.search(r"gmail", payload.get("tool_name", ""), re.I):
        sys.exit(0)
    pre(payload) if sys.argv[1:] == ["pre"] else post(payload)
