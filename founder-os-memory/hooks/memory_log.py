#!/usr/bin/env python3
"""SubagentStop: append one redacted line per role session to the vault.

Line shape: `YYYY-MM-DD | business | role | summary`. The summary is the
agent's own `## Log` line when it wrote one, otherwise the decision and gaps
fields of a Founder OS workflow result, otherwise its first sentence. Every
summary goes through `_memory.redact()` before it touches the disk, and the
line never carries more than 280 characters.

Only the log is written here. `memory.md` changes only through the
`memory-curate` skill, so a single bad session cannot rewrite what a role
believes.
"""
import datetime
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _memory as m  # noqa: E402

try:
    import fcntl
except ImportError:  # Windows: append without a lock
    fcntl = None

MAX_LEN = 280
LOG_HEADER = (
    "---\ntype: reference\nstatus: active\ntags: [agents, log]\n"
    "summary: Session log of the {role} role, one redacted line per session.\n"
    "---\n# {role} - session log\n\n"
)


def clean(s):
    s = re.sub(r"[`*_>#]", "", s or "")
    return re.sub(r"\s+", " ", s).replace("|", "/").strip()


def field(text, name):
    m_ = re.search(r"(?im)^[\s\-*`]*%s[`*]*\s*[:=-]\s*(.+)$" % name, text)
    return clean(m_.group(1)) if m_ else ""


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


def append(path, line, role):
    path.parent.mkdir(parents=True, exist_ok=True)
    new = not path.exists()
    with open(path, "a", encoding="utf-8") as fh:
        if fcntl:
            fcntl.flock(fh, fcntl.LOCK_EX)
        if new:
            fh.write(LOG_HEADER.format(role=role))
        fh.write(line + "\n")


def main():
    data = m.read_input()
    cfg = m.load_config()
    if not cfg or not cfg.get("log_enabled", True):
        return 0
    role = m.tracked_role(data.get("agent_type"), cfg)
    if not role:
        return 0
    rdir = m.role_dir(cfg, role)
    if not rdir.is_dir():  # the founder scaffolds roles with memory-setup
        return 0
    message = data.get("last_assistant_message") or ""
    if not message.strip():
        return 0
    businesses = m.load_businesses()
    business = m.business_of(message, data.get("cwd"), businesses)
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
