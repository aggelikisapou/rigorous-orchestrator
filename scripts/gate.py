#!/usr/bin/env python3
"""Hook-enforced sign-off gate: code changes need two PASS verdicts before stopping."""
import json
import os
import re
import sys
import tempfile
from pathlib import Path

AUDITORS = ("logic-math-auditor", "qa-reviewer")
DOC_SUFFIXES = {".md", ".txt", ".rst"}
MAX_BLOCKS = 3


def state_dir(session_id):
    base = os.environ.get("CLAUDE_PLUGIN_DATA") or tempfile.gettempdir()
    safe = re.sub(r"[^A-Za-z0-9_-]", "-", session_id)
    path = Path(base) / "gate" / safe
    path.mkdir(parents=True, exist_ok=True)
    return path


def mark_dirty(state):
    """Any change voids earlier sign-offs."""
    (state / "dirty").touch()
    for name in (*AUDITORS, "blocks"):
        (state / name).unlink(missing_ok=True)


def last_verdict(message):
    lines = [line.strip() for line in message.splitlines() if line.strip()]
    if not lines:
        return None
    match = re.fullmatch(r"[*`]*VERDICT:\s*(PASS|FAIL)[*`]*", lines[-1])
    return match.group(1) if match else None


def handle(event):
    state = state_dir(event.get("session_id", "unknown"))
    name = event.get("hook_event_name")

    if name == "PostToolUse":
        tool_input = event.get("tool_input", {})
        target = tool_input.get("file_path") or tool_input.get("notebook_path") or ""
        if Path(target).suffix.lower() not in DOC_SUFFIXES:
            mark_dirty(state)

    elif name == "SubagentStop":
        agent = event.get("agent_type", "").split(":")[-1]
        if agent == "builder":
            mark_dirty(state)  # also catches edits made through Bash
        elif agent in AUDITORS:
            verdict = last_verdict(event.get("last_assistant_message", ""))
            if verdict:
                (state / agent).write_text(verdict, encoding="utf-8")

    elif name == "Stop":
        if not (state / "dirty").exists() or event.get("background_tasks"):
            return None
        missing = [
            a for a in AUDITORS
            if not (state / a).exists() or (state / a).read_text(encoding="utf-8") != "PASS"
        ]
        if not missing:
            (state / "dirty").unlink()
            return None
        if "GATE: BLOCKED" in event.get("last_assistant_message", ""):
            return {"systemMessage": "Gate NOT passed: treat this work as unverified."}
        counter = state / "blocks"
        count = int(counter.read_text()) if counter.exists() else 0
        if count >= MAX_BLOCKS:
            return {"systemMessage": "Gate NOT passed after retries: treat this work as unverified."}
        counter.write_text(str(count + 1))
        return {
            "decision": "block",
            "reason": (
                f"Verification gate: no PASS from {', '.join(missing)} for the latest changes. "
                "Run the missing audits per rigorous-orchestrator:factory, or report the open "
                "problems and end with GATE: BLOCKED."
            ),
        }
    return None


def main():
    result = handle(json.load(sys.stdin))
    if result:
        print(json.dumps(result))


if __name__ == "__main__":
    main()
