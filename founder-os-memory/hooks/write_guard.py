#!/usr/bin/env python3
"""PreToolUse (Write|Edit|MultiEdit|NotebookEdit): two rules, nothing else.

1. This plugin's own agents (legal-navigator, tax-navigator, client-voice)
   write only into the vault inbox. Anything else is denied, and without a
   config there is no inbox, so they write nothing at all.
2. No subagent writes under the vault's agents folder. Role memory changes only
   from the main thread (the `memory-curate` skill or the founder), so a role
   cannot rewrite its own beliefs mid-session.

Every other call passes untouched: the main thread, Founder OS roles (already
held by Founder OS's own guard), and any other plugin's agents. On an internal
error the guard denies this plugin's agents and lets everyone else through.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _memory as m  # noqa: E402


def deny(reason):
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": "founder-os-memory: " + reason,
    }}))


def target(tool_input):
    tool_input = tool_input or {}
    return tool_input.get("file_path") or tool_input.get("notebook_path") or ""


def decide(data, cfg):
    agent_type = data.get("agent_type")
    if not agent_type:
        return None  # main thread
    path = target(data.get("tool_input"))
    if m.is_companion(agent_type):
        if not cfg:
            return "no memory config, so %s has no inbox to write to" % m.role_of(agent_type)
        if path and m.inside(path, m.inbox_dir(cfg)):
            return None
        return "%s may write only into the vault inbox (%s)" % (
            m.role_of(agent_type), cfg["inbox_dir"])
    if cfg and path and m.inside(path, m.agents_root(cfg)):
        return "role memory changes only from the main thread (skill memory-curate)"
    return None


def main():
    data = m.read_input()
    try:
        reason = decide(data, m.load_config())
    except Exception:
        reason = "guard error" if m.is_companion(data.get("agent_type")) else None
    if reason:
        deny(reason)
    return 0


if __name__ == "__main__":
    sys.exit(main())
