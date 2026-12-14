#!/usr/bin/env python3
"""SubagentStop: append one redacted line per role session to the vault.

Line shape: `YYYY-MM-DD | business | role | summary`. The summary is the
agent's own `## Log` line when it wrote one, otherwise the decision and gaps
fields of a Founder OS workflow result, otherwise its first sentence. Every
summary goes through `memory_lib.redact()` before it touches the disk, and the
line never carries more than 280 characters.

Only the log is written here. `memory.md` changes only through the
`memory-curate` skill, so a single bad session cannot rewrite what a role
believes.
"""
import datetime
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import memory_lib as m  # noqa: E402

try:
    import fcntl
except ImportError:  # Windows: append without a lock
    fcntl = None

MAX_LEN = 280
LOG_HEADER = (
    "---\ntype: reference\nstatus: active\ncreated: {date}\nupdated: {date}\nproject:\n"
    "tags: [agents, log]\n"
    "summary: Session log of the {role} role, one redacted line per session.\n"
    "---\n# {role} - session log\n\n"
)


def clean(s):
    s = re.sub(r"[`*>#]", "", s or "")
    return re.sub(r"\s+", " ", s).replace("|", "/").strip()


def field(text, name):
    """The value of a result field, inline or on the first line under it.

    Roles write `decision: x`, `**decision:** x`, `- `decision`: x` or a bold
    label followed by a list; all four yield the first line of the value.
    """
    m_ = re.search(r"(?im)^[ \t\-*`]*%s[`*]*[ \t]*[:=][`*]*[ \t]*(.*)$" % name, text)
    if not m_:
        return ""
    value = clean(m_.group(1))
    if value:
        return value
    for line in text[m_.end():].splitlines():
        line = clean(re.sub(r"^[ \t]*[-*]\s*", "", line))
        if line:
            return line
    return ""


def summarize(text):
    text = text or ""
    m_ = re.search(r"(?im)^#+\s*log\s*$\n+\s*(.+)$", text)
    if m_:
        return clean(m_.group(1))
    parts = []
    for name in ("decision", "gaps", "human_action"):
        value = field(text, name)
        if value:
            parts.append("%s: %s" % (name, value[:120]))
    if parts:
        return "; ".join(parts)
    first = clean(text.split("\n\n", 1)[0])
    return first[:160]


def log_business(text, businesses):
    """The business slug an agent put first in its own `## Log` line, if registered."""
    m_ = re.search(r"(?im)^#+\s*log\s*$\n+\s*[-*]?\s*([A-Za-z0-9_-]+)\s*\|", text or "")
    if m_ and m_.group(1) in businesses:
        return m_.group(1)
    return None


def from_transcript(path):
    """The agent's final report when the hook input carries none.

    Some hosts deliver a subagent's report through a handback tool call rather
    than a final text message; `last_assistant_message` is then empty. Read the
    agent's own transcript: the last assistant text, or the `message` of the
    last handback call, whichever came later.
    """
    last = ""
    try:
        with open(path, encoding="utf-8") as fh:
            for raw in fh:
                try:
                    item = json.loads(raw)
                except ValueError:
                    continue
                if item.get("type") != "assistant":
                    continue
                content = (item.get("message") or {}).get("content")
                if not isinstance(content, list):
                    continue
                for part in content:
                    if part.get("type") == "text" and part.get("text", "").strip():
                        last = part["text"]
                    elif part.get("type") == "tool_use" and "handback" in str(part.get("name", "")).lower():
                        msg = (part.get("input") or {}).get("message")
                        if isinstance(msg, str) and msg.strip():
                            last = msg
    except OSError:
        return ""
    return last


def final_message(data):
    message = data.get("last_assistant_message") or ""
    if message.strip():
        return message
    path = data.get("agent_transcript_path")
    if not path:
        return ""
    for _ in range(6):  # the transcript can lag the hook by a moment
        message = from_transcript(path)
        if re.search(r"(?im)^(#+\s*log\s*$|[\s\-*`]*decision[`*]*\s*:)", message):
            return message
        time.sleep(0.5)
    return message


def append(path, line, role):
    path.parent.mkdir(parents=True, exist_ok=True)
    new = not path.exists()
    with open(path, "a", encoding="utf-8") as fh:
        if fcntl:
            fcntl.flock(fh, fcntl.LOCK_EX)
        if new:
            fh.write(LOG_HEADER.format(role=role, date=datetime.date.today().isoformat()))
        fh.write(line + "\n")


def main():
    data = m.read_input()
    m.debug_dump("stop", data)
    cfg = m.load_config()
    if not cfg or not cfg.get("log_enabled", True):
        return 0
    role = m.role_of(data.get("agent_type"))
    if not role:
        return 0
    rdir = m.role_dir(cfg, role)
    if not rdir.is_dir():  # the founder scaffolds roles with memory-setup
        return 0
    message = final_message(data)
    if not message.strip():
        return 0
    businesses = m.load_businesses()
    business = log_business(message, businesses) or m.business_of(message, data.get("cwd"), businesses)
    summary = m.redact(summarize(message), m.load_terms(cfg, businesses))
    summary = clean(summary)
    if not summary:
        return 0
    line = "%s | %s | %s | %s" % (datetime.date.today().isoformat(), business, role, summary)
    if len(line) > MAX_LEN:
        line = line[:MAX_LEN - 3].rstrip() + "..."
    append(rdir / "log.md", line, role)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        sys.exit(0)
