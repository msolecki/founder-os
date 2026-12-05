"""Shared helpers for the role-memory hooks (memory-inject, memory-log, memory-guard).

Python 3.9, standard library only, like every other hook here.

The contract in one paragraph: the workspace keeps what is true about one
business; the founder's own Markdown vault keeps how each role works and what
it learned, under `<vault_root>/<agents_dir>/<role>/`. Memory is the one thing
that crosses businesses, so nothing that identifies a client, an amount or a
person may cross with it, and `redact()` is the only door. The crossing is
opt-in: without `~/.founder-os/memory.json` every memory hook is a no-op.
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
PACKAGE = Path(__file__).resolve().parents[1]

# Roles that carry a facts/ folder: their facts reach them at session start,
# because a role holds only gateway tools and cannot read the vault itself.
FACT_ROLES = frozenset({"legal-navigator", "tax-navigator"})

DEFAULTS = {
    "agents_dir": "AGENTS",
    "inbox_dir": "_inbox",
    "profile_max_chars": 1500,
    "memory_max_chars": 3500,
    "facts_max_chars": 3500,
    "log_enabled": True,
    "redact_terms_file": "",
}


def load_config():
    """The merged config, or None when the founder has not opted in."""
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


def package_roles():
    """The packaged roles, read from agents/ so a new role needs no edit here."""
    try:
        return frozenset(p.stem for p in (PACKAGE / "agents").glob("*.md"))
    except OSError:
        return frozenset()


def role_of(agent_type):
    """`founder-os:cfo` -> `cfo`. Anything that is not a packaged role -> None."""
    if not agent_type or not isinstance(agent_type, str):
        return None
    namespace, separator, bare = agent_type.rpartition(":")
    # Another plugin's `cfo` is a stranger, exactly as in ownership-guard.
    if separator and namespace.casefold() != "founder-os":
        return None
    folded = {name.casefold(): name for name in package_roles()}
    return folded.get(bare.strip().casefold())


def agents_root(cfg):
    return cfg["vault_root"] / cfg["agents_dir"]


def role_dir(cfg, role):
    return agents_root(cfg) / role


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


def split_frontmatter(text):
    """({key: value} for flat scalar keys, body) - enough for fact notes."""
    meta = {}
    if text.startswith("---\n"):
        end = text.find("\n---", 4)
        if end != -1:
            for line in text[4:end].splitlines():
                m = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
                if m:
                    meta[m.group(1)] = m.group(2).strip().strip("'\"")
            return meta, text[end + 4:].lstrip("\n")
    return meta, text


def inside(path, root):
    """True when `path` resolves inside `root` (symlinks and `..` resolved)."""
    try:
        p = Path(os.path.realpath(os.path.expanduser(str(path))))
        r = Path(os.path.realpath(os.path.expanduser(str(root))))
    except (OSError, ValueError):
        return False
    return p == r or r in p.parents


# ---------- the business registry (read-only, two keys) ----------

def load_businesses():
    """{slug: home} from ~/.founder-os/businesses.yaml; {} when absent or unread.

    The package parser owns that file; this reads only `businesses:` -> slug ->
    `home:`, so a shape it does not recognise yields {} rather than an error.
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
    """Client names: every file under each workspace's clients/, plus the founder's list."""
    terms = set()
    for home in businesses.values():
        try:
            for p in (Path(home) / "clients").iterdir():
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
