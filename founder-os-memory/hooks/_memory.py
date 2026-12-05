"""Shared helpers for the founder-os-memory hooks.

Python 3.9, standard library only, same floor as Founder OS itself.

The contract in one paragraph: a role's memory lives in the founder's own
Markdown vault, under `<vault_root>/<agents_dir>/<role>/`. Founder OS keeps
what is true about one business; the vault keeps how a role works and what it
learned, across businesses. So nothing that identifies a client, a number or a
person may cross from a session into the vault, and `redact()` is the only door.

No config file means the founder never opted in: every hook is then a silent
no-op, except the write guard, which still keeps this plugin's own agents out
of everything but the inbox.
"""
import json
import os
import re
import sys
from pathlib import Path

CONFIG_ENV = "FOUNDER_OS_MEMORY_CONFIG"
DEFAULT_CONFIG = Path.home() / ".founder-os" / "memory.json"
REGISTRY_ENV = "FOUNDER_OS_REGISTRY"
DEFAULT_REGISTRY = Path.home() / ".founder-os" / "businesses.yaml"

# The thirteen packaged Founder OS roles, and this plugin's own agents.
FOUNDER_OS_ROLES = frozenset({
    "chief-of-staff", "strategist", "board-member", "cfo",
    "positioning-advisor", "pipeline-coach", "network-manager",
    "brand-editor", "delivery-lead", "ops-engineer", "focus-coach",
    "skills-mentor", "portfolio-manager",
})
COMPANION_AGENTS = frozenset({"legal-navigator", "tax-navigator", "client-voice"})
KNOWN_ROLES = FOUNDER_OS_ROLES | COMPANION_AGENTS

DEFAULTS = {
    "agents_dir": "AGENTS",
    "inbox_dir": "_inbox",
    "inject_max_chars": 6000,
    "log_enabled": True,
    "extra_roles": [],
    "redact_terms_file": "",
}


def load_config():
    """Return the merged config dict, or None when the founder has not opted in."""
    path = Path(os.environ.get(CONFIG_ENV) or DEFAULT_CONFIG).expanduser()
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(raw, dict) or not raw.get("vault_root"):
        return None
    cfg = dict(DEFAULTS)
    cfg.update(raw)
    cfg["vault_root"] = Path(str(raw["vault_root"])).expanduser()
    return cfg


def role_of(agent_type):
    """`founder-os:cfo` -> `cfo`; `founder-os-memory:tax-navigator` -> `tax-navigator`."""
    if not agent_type or not isinstance(agent_type, str):
        return None
    return agent_type.rsplit(":", 1)[-1].strip() or None


def is_companion(agent_type):
    return role_of(agent_type) in COMPANION_AGENTS


def tracked_role(agent_type, cfg):
    """The role whose memory this agent reads and writes, or None."""
    role = role_of(agent_type)
    if role is None:
        return None
    extra = set(cfg.get("extra_roles") or [])
    if role in KNOWN_ROLES or role in extra:
        if re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", role):
            return role
    return None


def agents_root(cfg):
    return cfg["vault_root"] / cfg["agents_dir"]


def role_dir(cfg, role):
    return agents_root(cfg) / role


def inbox_dir(cfg):
    return cfg["vault_root"] / cfg["inbox_dir"]


def read_input():
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return {}
    return data if isinstance(data, dict) else {}


def debug_dump(event, data):
    """With FOUNDER_OS_MEMORY_DEBUG set to a folder, keep the raw hook input there."""
    folder = os.environ.get("FOUNDER_OS_MEMORY_DEBUG")
    if not folder:
        return
    try:
        Path(folder).mkdir(parents=True, exist_ok=True)
        name = "%s-%s.json" % (event, data.get("agent_id") or "main")
        (Path(folder) / name).write_text(json.dumps(data, indent=1), encoding="utf-8")
    except (OSError, TypeError, ValueError):
        pass


def strip_frontmatter(text):
    if text.startswith("---\n"):
        end = text.find("\n---", 4)
        if end != -1:
            return text[end + 4:].lstrip("\n")
    return text


def inside(path, root):
    """True when `path` resolves inside `root` (symlinks and `..` resolved)."""
    try:
        p = Path(os.path.realpath(os.path.expanduser(str(path))))
        r = Path(os.path.realpath(os.path.expanduser(str(root))))
    except (OSError, ValueError):
        return False
    return p == r or r in p.parents


# ---------- the business registry (read-only, tiny YAML subset) ----------

def load_businesses():
    """{slug: home_path} from ~/.founder-os/businesses.yaml; {} when absent.

    Founder OS owns that file and its parser; this reads only the two keys it
    needs, so a format it does not recognise yields {} rather than an error.
    """
    path = Path(os.environ.get(REGISTRY_ENV) or DEFAULT_REGISTRY).expanduser()
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return {}
    homes, in_block, slug = {}, False, None
    for line in lines:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if not line.startswith(" "):
            in_block = line.rstrip() == "businesses:"
            slug = None
            continue
        if not in_block:
            continue
        m = re.match(r"^  ([A-Za-z0-9_-]+):\s*$", line)
        if m:
            slug = m.group(1)
            continue
        m = re.match(r"^    home:\s*['\"]?(.+?)['\"]?\s*$", line)
        if m and slug:
            homes[slug] = os.path.expanduser(m.group(1))
    return homes


def business_of(text, cwd, businesses):
    """The business a session worked on, from paths it cited, else its cwd."""
    hits = [s for s, home in businesses.items() if home and home in (text or "")]
    if len(hits) == 1:
        return hits[0]
    for slug, home in businesses.items():
        if home and cwd and inside(cwd, home):
            return slug
    return "-"


# ---------- privacy ----------

_PATTERNS = [
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"), "[email]"),
    (re.compile(r"https?://\S+"), "[url]"),
    (re.compile(r"\b(?:sk|pk|ghp|gho|xox[abp])[-_][A-Za-z0-9_-]{8,}\b"), "[secret]"),
    (re.compile(r"\b(?=[A-Za-z0-9_-]*\d)(?=[A-Za-z0-9_-]*[A-Za-z])[A-Za-z0-9_-]{32,}\b"), "[secret]"),
    (re.compile(r"\b[A-Z]{2}\d{2}(?:\s?\d{4}){3,7}\b"), "[iban]"),
    (re.compile(r"(?:[$€£]\s?\d[\d\s.,]*\d?k?|\b\d[\d\s.,]*\s?(?:k|K|tys\.?|mln|zł|zl|PLN|EUR|USD|GBP|€|\$)(?![A-Za-z]))"), "[amount]"),
    (re.compile(r"(?<![\d-])(?!\d{4}-\d{2}-\d{2}\b)\+?\d[\d\s-]{7,}\d"), "[number]"),
]


def load_terms(cfg, businesses):
    """Client names from every workspace's clients/ files, plus the founder's list."""
    terms = set()
    for home in businesses.values():
        cdir = Path(home) / "clients"
        try:
            for p in cdir.iterdir():
                stem = p.stem.strip()
                if stem and not stem.startswith(("_", ".")) and len(stem) >= 3:
                    terms.add(stem.replace("-", " "))
                    terms.add(stem)
        except OSError:
            continue
    extra = cfg.get("redact_terms_file") if cfg else ""
    if extra:
        try:
            for line in Path(extra).expanduser().read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if line and not line.startswith("#"):
                    terms.add(line)
        except OSError:
            pass
    return sorted(terms, key=len, reverse=True)


def redact(text, terms=()):
    out = (text or "").replace(str(Path.home()), "~")
    for term in terms:
        out = re.sub(r"(?<!\w)" + re.escape(term) + r"(?!\w)", "[client]", out, flags=re.I)
    for pattern, repl in _PATTERNS:
        out = pattern.sub(repl, out)
    return out
