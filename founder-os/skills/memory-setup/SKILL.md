---
name: memory-setup
description: Connect the roles to the founder's own Markdown vault (Obsidian or any folder) so each keeps a profile, curated lessons and, for the navigators, dated facts across sessions - run once, in the main thread, when the founder wants roles to remember
---

# Memory Setup

Every role session starts cold. The workspace holds what is true about one
business; it does not hold what the CFO learned last month about how clients
pay, or what the Legal Navigator needs to know about this country. Role memory
keeps that in the founder's own vault, outside every workspace, and it is
opt-in: until this skill runs, the memory hooks do nothing.

This skill writes outside the workspace (`~/.founder-os/memory.json` and the
vault), so it runs in the main thread with the founder present and belongs to
no role.

## When to use

When the founder asks for roles that remember, names a notes vault, or wants
the Legal or Tax Navigator to work from facts. Run again to add folders for a
role a newer package ships; it never overwrites a file.

## Inputs

- The absolute path of the founder's Markdown vault folder. Ask; never guess.
- The folder agents may drop proposals into (default `_inbox`).
- The jurisdiction pack for the navigators: a folder name under
  `references/memory/packs/` (`pl` today), or none.
- The vault's own agent rules, if its root holds `AGENTS.md` or `CLAUDE.md`.

## Beliefs

- Memory that holds numbers goes stale the day it is written and is believed
  for a year. A role remembers methods and mistakes; the workspace remembers
  numbers, and the two never swap.
- A profile the founder wrote beats a hundred curated lessons: it is the one
  memory that states what they want rather than what happened. Three filled
  profiles are worth more than sixteen empty ones.
- Memory the founder cannot open and read is a black box with their name on
  it. It lives in their vault, in plain Markdown, or it does not live at all.

## Steps

1. **Ask for the vault, the inbox folder and the jurisdiction.**
2. **Read the vault's own rules.** If they restrict where agents write, show the
   founder this paragraph to add, and wait for their yes - their vault rules are
   their call:
   > `AGENTS/` holds Founder OS role profiles, knowledge indexes, curated memory,
   > session logs and navigator facts. The memory-log hook appends to
   > `*/log.md`; the `memory-curate` skill rewrites `*/memory.md`. Profiles,
   > knowledge indexes and facts change only with the founder's approval.
3. **Preview.** Run
   `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/memory_scaffold.py" --vault <path> --inbox-dir <dir> --jurisdiction <code> --dry-run`
   and show the list. If the variable is empty, find the script with
   `find ~/.claude/plugins -path '*founder-os*/scripts/memory_scaffold.py'`.
4. **Scaffold** with the same command without `--dry-run`, after the founder
   agrees. It writes `~/.founder-os/memory.json` once and one folder per role
   with `profile.md`, `knowledge.md`, `memory.md` and `log.md`; the two
   navigators also get `facts/`.
5. **Explain the privacy line.** The session log keeps one line per role
   session after redacting e-mails, amounts, phone numbers, URLs, secrets and
   every file name under each workspace's `clients/`. Offer a file of other
   names to hide (one per line) and set its path as `redact_terms_file` in
   `~/.founder-os/memory.json`.
6. **Fill three profiles with the founder.** Ask which roles they use most and
   write those `profile.md` files from their answers: what the role should
   weigh, what it must never do, how blunt to be.
7. **Point to the facts.** With a jurisdiction, say that `facts-refresh` drafts
   the first dated facts from the pack's official sources into the inbox, and
   that the navigators read only facts the founder promoted to `facts/`.
8. **Suggest the rhythm:** `memory-curate` weekly, `facts-refresh` monthly.
   Install nothing in a scheduler without an explicit yes; `setup-cadences` is
   the place for that.

## Output

`~/.founder-os/memory.json` and `<vault>/<agents_dir>/` with `_team.md` and one
folder per role. Nothing in the workspace changes.

## Guardrails

Never overwrite a vault file. Never edit the vault's own rules without the
founder's yes. Never copy workspace state into the vault: memory holds how
roles work, never a client, an amount or a person.
