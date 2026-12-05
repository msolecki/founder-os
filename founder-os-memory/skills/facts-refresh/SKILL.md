---
name: facts-refresh
description: Re-check the legal and tax facts the navigators rely on against official sources of the jurisdiction pack, and propose changes as inbox notes. Run monthly or when a watched date passes. Reads the web; never edits a fact itself.
---

# Facts Refresh

The navigators read facts and never touch the web; this skill is the one place
the web comes in, in the main thread, so the founder can see every source.

## Inputs

- `~/.founder-os/memory.json`: `vault_root`, `agents_dir`, `inbox_dir`,
  `jurisdiction`.
- The pack: `${CLAUDE_PLUGIN_ROOT}/packs/<jurisdiction>/sources.yaml`. No
  jurisdiction or no pack: stop and say so.
- Facts: `<vault_root>/<agents_dir>/{legal,tax}-navigator/facts/*.md`.

## Steps

1. List facts whose `review-after` has passed, whose `last-verified` is older
   than 30 days, or whose `## Watch` names a date that has passed.
2. For each, open only the sources listed for its `topic` in the pack (and the
   fact's own `source` when it is on one of those hosts). Search results and
   secondary sites may help you find the official page; they never verify a
   fact.
3. Same fact on the official page: propose a `last-verified` bump.
   Changed fact, new date, a draft that became law (or died): propose a
   change with the old and new wording side by side and the URL.
4. Write proposals as one inbox note per fact (`status: inbox`,
   tag `facts-refresh`), never by editing the fact. The founder promotes them.
5. Missing topic coverage (a pack topic with no fact): list it as a gap; draft
   a new fact from `templates/fact.md` into the inbox only when the official
   source states it plainly.
6. Never interpret: no "this means you should". A fact says what the rule says,
   from when, for whom, and where it is written.

## Report

First line: facts checked, unchanged, changed, new, unreachable sources. Then
one line per proposal with its inbox path.
