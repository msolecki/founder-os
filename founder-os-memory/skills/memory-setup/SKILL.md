---
name: memory-setup
description: Connect Founder OS roles to a Markdown vault (Obsidian or any folder) so each role keeps a profile and a memory across sessions. Run once after installing founder-os-memory, or to add missing role folders.
---

# Memory Setup

Run in the main thread with the founder present. Nothing here is overwritten:
the scaffold creates what is missing and reports what it kept.

## Steps

1. **Ask for the vault.** The absolute path of the Markdown folder the founder
   keeps notes in (an Obsidian vault's content folder works). Ask for the
   folder agents may drop proposals into (default `_inbox`) and the
   jurisdiction pack for the navigators (`pl`, or none). Do not guess a path.
2. **Check the vault's own rules.** If the vault root holds an `AGENTS.md` or
   `CLAUDE.md`, read it. If it restricts where agents write, show the founder
   the paragraph to add before going on:
   > `<agents_dir>/` holds role profiles, knowledge indexes, memory and session
   > logs of Founder OS roles. The founder-os-memory hook appends to
   > `*/log.md`; the `memory-curate` skill rewrites `*/memory.md`. Profiles,
   > knowledge indexes and facts change only with the founder's approval.
   Wait for their yes; editing their vault rules is their call.
3. **Preview, then scaffold.** Run
   `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/scaffold.py" --vault <path> --inbox-dir <dir> --jurisdiction <code> --dry-run`,
   show the list, and run it again without `--dry-run` after the founder agrees.
   If the variable is empty, find the script with
   `find ~/.claude/plugins -path '*founder-os-memory*/scripts/scaffold.py'`.
4. **Client names.** Explain that the session log already redacts e-mails,
   amounts, phone numbers, secrets and every file name under `clients/` in each
   Founder OS workspace. Offer a list file for other names (one per line) and
   set its path as `redact_terms_file` in `~/.founder-os/memory.json`.
5. **First profiles.** Open `<agents_dir>/_team.md` with the founder and ask
   which three roles they use most. Fill those `profile.md` files from their
   answers, and their `knowledge.md` with absolute paths to the documents that
   win on conflict for each business.
6. **Rhythm.** Suggest `memory-curate` weekly and, with a pack, `facts-refresh`
   monthly, as scheduled tasks or a calendar reminder. Never install a
   scheduler entry without the founder's explicit yes.

## Done when

`~/.founder-os/memory.json` exists, every role folder has four files, and the
founder has seen where their role memory lives.
