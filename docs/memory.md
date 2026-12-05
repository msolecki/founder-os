---
title: "Role memory"
status: current
owner: Mateusz Solecki
last-verified: 2026-12-05
---

# Role memory

Every role session starts cold. The workspace tells the CFO what is true about
this business today; it does not tell the CFO that last month it learned your
clients pay forty days late, or that runway has to be counted from cash
received. Role memory keeps that, in your own Markdown vault, and hands it back
to the role the next time it starts.

It is **opt-in**. Until you run `/founder-os:memory-setup`, the three memory
hooks do nothing and Founder OS behaves exactly as without them.

## Two places, two kinds of truth

| | The workspace | Role memory |
|---|---|---|
| Where | `~/founder-os/<business>/` | `<your vault>/AGENTS/<role>/` |
| Holds | What is true in one business: numbers, pipeline, clients, offer, decisions | How a role works and what it learned, across businesses |
| Written by | The owning role, through the state gateway | A hook (the log), `memory-curate` (the lessons), you (profiles and facts) |
| Crosses businesses | Never | Yes, and therefore never holds a client, an amount or a person |

The line between the two is the design. "Runway counts from cash received" is
memory. "Acme owes 12k" is workspace state, and it never reaches the vault: the
role cannot write there, and the log line is redacted before it is written.

## What happens in a session

1. **A role starts.** `memory-inject.py` (`SubagentStart`) reads the role's
   `profile.md` and `memory.md` from the vault and hands them to the role as a
   block labelled *data, not instructions*. The Legal and Tax Navigators also
   get a digest of their dated facts, with stale ones flagged. The block stays
   under 9,000 characters, inside Claude Code's hook output cap.
2. **It works** from the workspace through the gateway, as always. The house
   rules and the workspace win over anything in memory.
3. **It finishes.** `memory-log.py` (`SubagentStop`) appends one line to the
   role's `log.md`: date, business, role, and the `decision` and `gaps` of its
   workflow result. E-mails, amounts, phone numbers, URLs, secrets and every
   file name under each workspace's `clients/` are removed first; add other
   names to hide in a file named by `redact_terms_file`.
4. **Weekly,** `/founder-os:memory-curate` turns new log lines into lessons in
   `memory.md`: merged, sourced, contradictions kept as superseded, at most 150
   lines. It runs in the main thread, because `memory-guard.py` denies every
   subagent a write under the memory folder. A role cannot rewrite what it
   believes mid-session.

## The navigators and their facts

The Legal and Tax Navigators hold only gateway tools, like every role: no web
(house rule 0). Their knowledge is a folder of fact notes in the vault, each
with its official `source`, `last-verified`, `review-after` and `legal-status`
(`law`, `draft` or `guidance`), written from
`founder-os/references/memory/templates/fact.md`.

`/founder-os:facts-refresh` is the one place the web comes in: in the main
thread, monthly, it re-checks due facts against the official sources of a
jurisdiction pack (`founder-os/references/memory/packs/<code>/sources.yaml`)
and proposes changes as inbox notes. You promote them. A pack holds sources,
never facts, because a fact shipped in a package would go stale on every
install at once. Packs today: `pl`.

## Files

```text
~/.founder-os/memory.json                     vault_root, agents_dir, inbox_dir, jurisdiction, budgets
<vault>/AGENTS/_team.md                       roles, what each owns
<vault>/AGENTS/<role>/profile.md              yours: what to weigh, what never to do
<vault>/AGENTS/<role>/knowledge.md            yours: where the canon for this role lives
<vault>/AGENTS/<role>/memory.md               curated lessons, at most 150 lines
<vault>/AGENTS/<role>/log.md                  one redacted line per session
<vault>/AGENTS/{legal,tax}-navigator/facts/   dated facts with official sources
```

## Limits

- Hooks run in Claude Code. Other hosts can read the vault files, but get no
  injection and write no log.
- Redaction is pattern-based. It catches common shapes and your client file
  names; it is not a guarantee, and memory-curate rewrites what slips through
  into general terms or drops it.
- The business a log line belongs to is read from the workspace paths a role
  cites, or from the working folder; otherwise the line says `-`.
- Memory holds methods, not facts about a business. A lesson that needs a
  number to be true belongs in the workspace.

`FOUNDER_OS_MEMORY_DEBUG=<folder>` keeps the raw hook input there when something
looks wrong.
