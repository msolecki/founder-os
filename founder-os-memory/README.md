# Founder OS Memory

Founder OS gives a company of one an executive team: thirteen roles, each owning
one decision, working from Markdown files about one business. Every session
starts cold, though. The CFO that learned last month that your clients pay 40
days late has to learn it again.

This companion plugin gives each role a memory that outlives the session, kept
where you already keep your notes, and adds three navigators Founder OS
deliberately leaves out: legal, tax and the client's voice.

## The idea in three layers

| Layer | Where | Holds | Written by |
|---|---|---|---|
| Business state | `~/founder-os/<business>/` (Founder OS) | Numbers, pipeline, clients, offer, goals, decisions | Founder OS roles, through their gateway |
| Role memory | `<your vault>/AGENTS/<role>/` | Profile, knowledge index, lessons, session log | You, a hook, and the weekly `memory-curate` |
| Plugins | Claude Code | Roles, skills, hooks | Nobody at run time |

The line between the first two is the whole design. The vault keeps **how** a
role works and what it learned ("runway counts from cash received, not invoices
sent"). It never keeps **what** is true in one business ("client X owes 12k").
That keeps Founder OS's rule that role state does not cross business
boundaries, and it keeps client data out of a vault you may sync or publish.

## How a session moves

1. A role starts. The `SubagentStart` hook hands it `profile.md` and
   `memory.md` as data, labelled as such, with the paths of its knowledge index.
2. It works from the business state, as Founder OS always did.
3. It finishes. The `SubagentStop` hook appends one line to its `log.md`:
   `date | business | role | decision, gaps or its own ## Log line`, after
   redacting e-mails, amounts, phone numbers, secrets, URLs and every client
   file name in your workspaces.
4. Weekly, `memory-curate` turns new log lines into lessons in `memory.md`,
   merged, sourced and capped at 150 lines. Nothing else rewrites memory: a
   write guard stops every subagent from editing role memory.

## The navigators

| Agent | Owns the decision | Tools |
|---|---|---|
| `legal-navigator` | Which legal questions a decision raises, which a lawyer must answer, and what to bring them | Read, Grep, Glob, Write (inbox only) |
| `tax-navigator` | Which tax and social-security obligations and deadlines a decision touches, and what to bring the adviser | Read, Grep, Glob, Write (inbox only) |
| `client-voice` | Whether a buyer from the ideal client profile would buy this as described, and what would stop them | Read, Grep, Glob, Write (inbox only) |

They hold Founder OS's House Rule 0: no tool that reaches the outside world.
They give sourced facts, questions and a brief for a professional; never a
recommendation. Legal and tax facts are dated notes in your vault. The web
comes in only through the `facts-refresh` skill, in the main thread, and only
from the official sources of a [jurisdiction pack](packs/README.md).

## Install

```text
/plugin marketplace add msolecki/founder-os
/plugin install founder-os-memory@founder-os
/founder-os-memory:memory-setup
```

`memory-setup` asks for your vault folder, previews the files it will create,
and never overwrites one. Until it runs, every hook is a silent no-op.

## Files it creates

```text
~/.founder-os/memory.json              config: vault_root, agents_dir, inbox_dir, jurisdiction
<vault>/AGENTS/_team.md                hub: roles, what each owns
<vault>/AGENTS/<role>/profile.md       yours: scope, style, what it will not do
<vault>/AGENTS/<role>/knowledge.md     yours: pointers to the canon per business
<vault>/AGENTS/<role>/memory.md        curated lessons, at most 150 lines
<vault>/AGENTS/<role>/log.md           one redacted line per session
<vault>/AGENTS/{legal,tax}-navigator/facts/   dated facts with official sources
```

## Rhythm

| When | What |
|---|---|
| Every role session | Hooks inject memory and append the log line |
| Weekly | `memory-curate` |
| Monthly | `facts-refresh`, with a jurisdiction pack |

## Limits

- Hooks run in Claude Code. Other surfaces read the vault files but get no
  injection or log.
- Redaction is pattern-based. It catches the common shapes and your client
  file names; it is not a guarantee. Keep the `## Log` lesson general.
- The business a session belongs to is read from the workspace paths a role
  cites or from the working folder. Otherwise the log says `-`.

## Tests

`python3 -m unittest tests.test_memory_companion` from the repository root.
