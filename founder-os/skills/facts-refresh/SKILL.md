---
name: facts-refresh
description: Re-check the legal and tax facts the navigators rely on against the official sources of the jurisdiction pack, and propose changes as inbox notes for the founder to promote - run monthly in the main thread or when a watched date passes; never edits a fact
---

# Facts Refresh

The Legal and Tax Navigators hold only gateway tools: no web, by house rule 0.
They read facts the founder approved, delivered at session start from the
vault. This skill is the one place the web comes in, in the main thread, where
the founder sees every source, and it only proposes.

## When to use

Monthly. When a fact's `review-after` date has passed (the navigators flag it
STALE). When a watched date in a fact passes: a law taking effect, a draft
being voted. After `memory-setup`, to draft the first facts of a pack.

## Inputs

- `~/.founder-os/memory.json`: `vault_root`, `agents_dir`, `inbox_dir`,
  `jurisdiction`.
- The pack: `${CLAUDE_PLUGIN_ROOT}/references/memory/packs/<jurisdiction>/sources.yaml`.
  No jurisdiction, or no such pack: stop and say so.
- Facts: `<vault_root>/<agents_dir>/{legal,tax}-navigator/facts/*.md`, written
  from `references/memory/templates/fact.md`.

## Beliefs

- A fact without a date is a rumour. Every fact carries when it was verified
  and when it must be checked again, and a fact past that date is flagged even
  if it is still true.
- The official text is the only source that verifies. A summary by a law firm
  or an accounting blog is how you find it, and it is wrong often enough that
  quoting it as the source is the mistake this skill exists to prevent.
- The most dangerous fact is the announced change. Founders plan around the
  delay that was promised and miss the duty that is still law.

## Steps

1. **List what is due:** facts past `review-after`, facts verified more than 30
   days ago, facts whose `## Watch` date has passed, and pack topics with no
   fact at all.
2. **Verify only on the pack's sources** for the fact's `topic`, and on the
   fact's own `source` when it is one of those hosts. A search result or a law
   firm's page may help find the official page; it never verifies a fact.
3. **Same rule on the official page:** propose a `last-verified` bump and a new
   `review-after`.
4. **Changed rule, new date, a draft that became law or died:** propose the new
   wording beside the old, with the URL and the date read.
5. **Missing topic:** draft a new fact from the template only when the official
   source states it plainly; otherwise list it as a gap.
6. **Write every proposal as one inbox note** (`status: inbox`, tag
   `facts-refresh`). Never edit a file in `facts/`: the founder promotes.
7. **Never interpret.** A fact says what the rule says, from when, for whom,
   and where it is written. "So you should" belongs to the adviser.

## Output

Inbox notes, one per proposal. First line of the report: facts checked,
unchanged, changed, new, unreachable sources; then one line per proposal with
its inbox path.

## Guardrails

Never edit `facts/`, a profile or a workspace file. Never treat a secondary
source as verification. Never present a draft as law. Never send, file or
submit anything.
