#!/usr/bin/env python3
"""Create the memory config and the vault folders for every role. Never overwrites.

    python3 scaffold.py --vault ~/notes [--agents-dir AGENTS] [--inbox-dir _inbox]
                        [--jurisdiction pl] [--dry-run]

Writes `~/.founder-os/memory.json` (or $FOUNDER_OS_MEMORY_CONFIG) only when it
does not exist yet, then `<vault>/<agents_dir>/_team.md` and, per role,
`profile.md`, `knowledge.md`, `memory.md` and `log.md` from the plugin's
templates. Navigators also get an empty `facts/` folder. A file that exists is
reported and left alone, so running it twice is safe.
"""
import argparse
import datetime
import json
import os
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[1]
TEMPLATES = PLUGIN / "templates"

# Owned decision and main skills per role, as Founder OS 3.x states them.
ROLES = {
    "chief-of-staff": ("What deserves the founder's attention right now and which specialist handles it.",
                       "capture, daily-brief, weekly-review, monthly-review, decision-log, situation-review"),
    "strategist": ("What bet the company makes this quarter and what it kills.",
                   "quarterly-planning, bet-sizing, kill-or-continue, experiment, annual-review"),
    "board-member": ("Whether a plan survives contact with reality.",
                     "red-team, assumption-audit, premortem"),
    "cfo": ("Whether the company can afford something and whether it actually makes money.",
            "revenue-review, signal-check, runway-forecast, profitability-analysis, rate-raise"),
    "positioning-advisor": ("Exactly who the company serves and what it sells them.",
                            "icp-definition, offer-design, pricing-strategy"),
    "pipeline-coach": ("What happens next with each prospect.",
                       "pipeline-review, outreach-draft, proposal-draft, win-loss-analysis"),
    "network-manager": ("Who to talk to and when to follow up.", "relationship-map, follow-up-sweep"),
    "brand-editor": ("What gets published and where, and how the founder sounds.",
                     "content-plan, voice-capture, content-draft, audience-research"),
    "delivery-lead": ("Whether the company can take work on and whether what it ships is good enough.",
                      "capacity-check, scope-guard, client-health, delivery-retro"),
    "ops-engineer": ("What to automate and what to tolerate.", "automation-audit, tool-stack-review"),
    "focus-coach": ("What goes in the calendar and what comes out.", "week-plan, calendar-audit, energy-audit"),
    "skills-mentor": ("Which capability to build next and how.", "skill-gap, learning-plan"),
    "portfolio-manager": ("How the founder's hours and cash split across businesses.", "portfolio-review"),
    "legal-navigator": ("Which legal questions a decision raises, which a lawyer must answer, and what to bring them.",
                        "facts/ in this folder, facts-refresh"),
    "tax-navigator": ("Which tax and social-security obligations and deadlines a decision touches, and what to bring the adviser.",
                      "facts/ in this folder, facts-refresh"),
    "client-voice": ("Whether a buyer from the ideal client profile would buy this as described, and what would stop them.",
                     "personas and journeys listed below"),
}
NAVIGATORS = ("legal-navigator", "tax-navigator")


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
    cfg_path = Path(os.environ.get("FOUNDER_OS_MEMORY_CONFIG") or Path.home() / ".founder-os" / "memory.json")
    cfg_path = cfg_path.expanduser()
    if cfg_path.exists():
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        report.append("kept     %s" % cfg_path)
    else:
        if not args.vault:
            ap.error("--vault is required on first run")
        cfg = {"vault_root": str(Path(args.vault).expanduser()), "agents_dir": args.agents_dir,
               "inbox_dir": args.inbox_dir, "jurisdiction": args.jurisdiction,
               "inject_max_chars": 6000, "log_enabled": True, "redact_terms_file": ""}
        write(cfg_path, json.dumps(cfg, indent=2) + "\n", args.dry_run, report)
    vault = Path(cfg["vault_root"]).expanduser()
    if not vault.is_dir():
        raise SystemExit("vault folder does not exist: %s" % vault)
    agents = vault / cfg.get("agents_dir", "AGENTS")
    date = datetime.date.today().isoformat()
    rows = "\n".join("| %s | %s | [[%s/profile\\|%s]] |" % (r, d.rstrip("."), r, r) for r, (d, _) in ROLES.items())
    write(agents / "_team.md", render("team.md", date=date, rows=rows), args.dry_run, report)
    for role, (decision, skills) in ROLES.items():
        rdir = agents / role
        write(rdir / "profile.md", render("profile.md", date=date, role=role, owned_decision=decision),
              args.dry_run, report)
        write(rdir / "knowledge.md", render("knowledge.md", date=date, role=role, skills="- " + skills),
              args.dry_run, report)
        write(rdir / "memory.md", render("memory.md", date=date, role=role), args.dry_run, report)
        write(rdir / "log.md", render("log.md", role=role), args.dry_run, report)
        if role in NAVIGATORS and not (rdir / "facts").exists():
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
