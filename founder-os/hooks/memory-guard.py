#!/usr/bin/env python3
"""PreToolUse (Write|Edit|MultiEdit|NotebookEdit): no subagent edits role memory.

Role memory lives in the founder's vault and changes only from the main
thread: the memory-log hook appends to `log.md`, the `memory-curate` skill
rewrites `memory.md`, and the founder edits profiles and facts. A subagent that
could write there could rewrite what a role believes mid-session, from text it
read in an untrusted file. Packaged roles hold no file tools at all; this keeps
every other subagent out too.

Everything else passes untouched, and without `~/.founder-os/memory.json` there
is no vault to protect, so the hook does nothing. On an internal error it lets
the call through, like ownership-guard: coverage is not what a false deny costs.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import memory_lib as m  # noqa: E402


def target(tool_input):
    tool_input = tool_input or {}
    return tool_input.get("file_path") or tool_input.get("notebook_path") or ""


def decide(data, cfg):
    if not cfg or not data.get("agent_type"):
        return None  # not opted in, or the main thread
    path = target(data.get("tool_input"))
    if path and m.inside(path, m.agents_root(cfg)):
        return ("role memory changes only from the main thread "
                "(memory-curate, or the founder)")
    return None


def main():
    data = m.read_input()
    try:
        reason = decide(data, m.load_config())
    except Exception:
        reason = None
    if reason:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": "Founder OS memory: " + reason,
        }}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
