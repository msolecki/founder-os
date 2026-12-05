---
title: "Founder OS — Documentation"
status: current
owner: Mateusz Solecki
last-verified: 2026-10-25
---

# Founder OS — Documentation

Founder OS is for a solo service founder using
[Claude Code](https://code.claude.com/docs). Describe one
situation or run the `situation-review` workflow; it routes a source-linked decision into a
local Markdown workspace. Behind that first path are **16 agents, 63 skills, 11
optional cadences**, one owner per file, an authoritative local state gateway,
and multi-business support when the core loop is already understood.

It does not run the company for you. It gives your decisions persistent state,
an owner, and a review rhythm.

This directory is the **complete documentation set**. It is written for two
readers: the **operator** running the package on their own business, and the
**maintainer** developing against it. Where a fact has a single source of truth
in the package itself, these pages point at it rather than copy it — a second
copy of a map goes stale silently, which is the exact failure the package is
built to prevent.

## Start here

| If you want to… | Read |
|---|---|
| Install and run it for the first time | [`getting-started.md`](getting-started.md) |
| Understand the idea before the mechanics | [`concepts.md`](concepts.md) |
| See how the machine actually works | [`architecture.md`](architecture.md) |
| Know which agent owns which decision | [`agents.md`](agents.md) |
| Find the right command | [`commands.md`](commands.md) |
| Understand data boundaries and the host | [`trust.md`](trust.md) |
| Look up a term | [`glossary.md`](glossary.md) |

## Operating it

- **[`concepts.md`](concepts.md)** — the mental model (founder as CEO, an org of
  agents, one decision each, shared Markdown state).
- **[`glossary.md`](glossary.md)** — every term a new reader meets, one or two
  lines each, linked to the page that explains it.
- **[`workspace-state.md`](workspace-state.md)** — every workspace file, its
  owner, its pinned sections, and how work moves through them. Includes the
  guided tour of the `studio-north` example.
- **[`commands.md`](commands.md)** — all 63 skills grouped by the agent that
  runs them, the system commands, and the cadence schedule.
- **[`cadences.md`](cadences.md)** — how `setup-cadences` safely previews and
  installs local cron, launchd, or persistent user-systemd jobs.
- **[`dashboard.md`](dashboard.md)** — what `/dashboard` renders, every flag it
  takes, what `_dashboard/` holds, and why nothing on the page is evidence.
- **[`multi-business.md`](multi-business.md)** — running more than one company of
  one from one machine.
- **[`house-rules.md`](house-rules.md)** — the seven rules every agent obeys,
  explained for the person relying on them.
- **[`data-integrity.md`](data-integrity.md)** — how outside claims are tiered
  before they enter a file, how entities are linked, and how the package learns
  your voice.
- **[`memory.md`](memory.md)** — opt-in role memory in your own Markdown
  vault: what each role remembers, what never crosses into it, and how the
  Legal and Tax Navigators get dated facts without a web tool.
- **[`troubleshooting.md`](troubleshooting.md)** — `founder-os-doctor`, stable
  gateway failures, host-hook boundaries, and the questions people actually ask.

## Building on it

- **[`architecture.md`](architecture.md)** — plugin layout, the shared
  eight-tool state gateway, sibling orchestration, generated files, and
  how Claude Code loads the plugin.
- **[`enforcement.md`](enforcement.md)** — the ownership map, authoritative
  gateway, host-hook defense, build validator, and security-boundary limits.
- **[`development.md`](development.md)** — how to add a skill or an agent, every
  check the validator runs, the test suite, CI, and versioning.
- **[`pitfalls.md`](pitfalls.md)** — settings that look like defects and are
  deliberate, why, and what breaks if they are "fixed".
- **[`decisions.md`](decisions.md)** — the project's decision log (D1…), with
  the commit behind each decision.
- **[`backlog.md`](backlog.md)** — known follow-ups, tracked rather than fixed.

The rendered site also carries the [changelog](../CHANGELOG.md), copied in at
build time as `changelog.html`.

## Canonical sources (the maps these docs describe)

These live in the package and are the source of truth. When a doc and one of
these disagree, the file wins.

| Source | What it is |
|---|---|
| [`founder-os/references/guidance.md`](../founder-os/references/guidance.md) | The guidance loaded into every session. |
| [`founder-os/README.md`](../founder-os/README.md) | Product philosophy and what the package refuses to do. |
| [`founder-os/COMMANDS.md`](../founder-os/COMMANDS.md) | The generated command catalogue (never hand-edited). |
| [`founder-os/references/house-rules.md`](../founder-os/references/house-rules.md) | The seven house rules, in full. |
| [`founder-os/references/ownership.yaml`](../founder-os/references/ownership.yaml) | Who owns each file and what sections live in it. |
| [`founder-os/references/multi-business.md`](../founder-os/references/multi-business.md) | The multi-business procedure. |
| [`founder-os/references/ingestion-gate.md`](../founder-os/references/ingestion-gate.md) | The claim-tiering procedure. |
| [`founder-os/references/linking.md`](../founder-os/references/linking.md) | The `[[slug]]` linking rule. |
| [`founder-os/references/skill-template.md`](../founder-os/references/skill-template.md) | The shape every skill follows. |
| [`examples/studio-north/`](../examples/studio-north/) | A fictional, contract-shaped workspace. |
