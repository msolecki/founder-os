#!/usr/bin/env python3
"""Create the role-memory config and vault folders. Never overwrites a file.

    python3 memory_scaffold.py --vault ~/notes [--agents-dir AGENTS] [--inbox-dir _inbox]
                               [--jurisdiction pl] [--dry-run]

Writes `~/.founder-os/memory.json` (or $FOUNDER_OS_MEMORY_CONFIG) only when it
does not exist yet, then `<vault>/<agents_dir>/_team.md` and, per packaged
role, `profile.md`, `knowledge.md`, `memory.md` and `log.md` from
`references/memory/templates/`. The two navigators also get an empty `facts/`.
Roles are read from `agents/`, so a new role needs no edit here. A file that
exists is reported and left alone: running it twice is safe.

Python 3.9, standard library only. Used by the `memory-setup` skill.
"""
import argparse
import datetime
import json
import os
import re
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[1]
TEMPLATES = PACKAGE / "references" / "memory" / "templates"
UNIVERSAL = {"context-load", "ingestion-gate", "guardrails", "state-integrity"}
FACT_ROLES = ("legal-navigator", "tax-navigator")


def roles():
    """{role: (owned decision, role skills)} from each agent's frontmatter."""
    found = {}
    for path in sorted((PACKAGE / "agents").glob("*.md")):
        text = path.read_text(encoding="utf-8")
        head = text.split("\n---", 1)[0]
        desc = re.search(r"^description:\s*(.+)$", head, re.M)
        decision = desc.group(1).split(". ")[0].strip() if desc else ""
        decision = re.sub(r"^Decides\s+", "", decision).rstrip(".")
        decision = decision[:1].upper() + decision[1:] + "." if decision else ""
        skills = re.findall(r"^\s+-\s+([a-z0-9-]+)\s*$", head.split("skills:", 1)[-1].split("tools:", 1)[0], re.M)
        found[path.stem] = (decision, [s for s in skills if s not in UNIVERSAL])
    return found


def render(name, **values):
    text = (TEMPLATES / name).read_text(encoding="utf-8")
    for key, value in values.items():
        text = text.replace("{%s}" % key, value)
    return text


def write(path, text, dry, report):
    if path.exists():
        report.append("kept     %s" % path)
        return
    report.append("created  %s" % path)
    if not dry:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--vault")
    ap.add_argument("--agents-dir", default="AGENTS")
    ap.add_argument("--inbox-dir", default="_inbox")
    ap.add_argument("--jurisdiction", default="")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    report = []
    cfg_path = Path(os.environ.get("FOUNDER_OS_MEMORY_CONFIG")
                    or Path.home() / ".founder-os" / "memory.json").expanduser()
    if cfg_path.exists():
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        report.append("kept     %s" % cfg_path)
    else:
        if not args.vault:
            ap.error("--vault is required on first run")
        cfg = {"vault_root": str(Path(args.vault).expanduser()),
               "agents_dir": args.agents_dir, "inbox_dir": args.inbox_dir,
               "jurisdiction": args.jurisdiction, "log_enabled": True,
               "redact_terms_file": ""}
        write(cfg_path, json.dumps(cfg, indent=2) + "\n", args.dry_run, report)
    vault = Path(cfg["vault_root"]).expanduser()
    if not vault.is_dir():
        raise SystemExit("vault folder does not exist: %s" % vault)
    agents = vault / cfg.get("agents_dir", "AGENTS")
    date = datetime.date.today().isoformat()
    team = roles()
    rows = "\n".join("| %s | %s | [[%s/profile\\|%s]] |" % (r, d.rstrip("."), r, r)
                     for r, (d, _) in team.items())
    write(agents / "_team.md", render("team.md", date=date, rows=rows), args.dry_run, report)
    for role, (decision, skills) in team.items():
        rdir = agents / role
        write(rdir / "profile.md", render("profile.md", date=date, role=role,
                                          owned_decision=decision), args.dry_run, report)
        write(rdir / "knowledge.md", render("knowledge.md", date=date, role=role,
                                            skills="- " + (", ".join(skills) or "-")),
              args.dry_run, report)
        write(rdir / "memory.md", render("memory.md", date=date, role=role), args.dry_run, report)
        write(rdir / "log.md", render("log.md", role=role), args.dry_run, report)
        if role in FACT_ROLES and not (rdir / "facts").exists():
            report.append("created  %s/" % (rdir / "facts"))
            if not args.dry_run:
                (rdir / "facts").mkdir(parents=True, exist_ok=True)
    inbox = vault / cfg.get("inbox_dir", "_inbox")
    if not inbox.exists():
        report.append("missing  %s (create it, or set inbox_dir in %s)" % (inbox, cfg_path))
    print("\n".join(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
