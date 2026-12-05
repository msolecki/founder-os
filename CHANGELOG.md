# Changelog

All notable changes to Founder OS. Versions follow the plugin's
`founder-os/.claude-plugin/plugin.json`.

## Unreleased

**Roles that remember, opt-in: `/memory-setup`.** Each role can keep a profile and curated lessons in your own Markdown vault (Obsidian or any folder), under `<vault>/AGENTS/<role>/`. Three new hooks carry it: `memory-inject.py` (`SubagentStart`) hands a role its profile and lessons as data, under 9,000 characters; `memory-log.py` (`SubagentStop`) appends one line per role session after redacting e-mails, amounts, phone numbers, URLs, secrets and every client file name; `memory-guard.py` denies every subagent a write under the memory folder, so a role cannot rewrite its own beliefs mid-session. `/memory-curate` turns the log into lessons weekly, in the main thread. Memory crosses businesses, so it holds methods, never a client, an amount or a person. Without `~/.founder-os/memory.json` all three hooks do nothing. See [`docs/memory.md`](docs/memory.md).

**Three new roles: Legal Navigator, Tax Navigator, Client Voice.** The CFO still refuses tax and legal advice; the navigators now turn that refusal into something to act on: `legal-brief` and `tax-brief` write a brief for the lawyer or adviser into the new `drafts/legal/` and `drafts/tax/` (draft vocabulary, `## Sent` only from your report), built from dated facts with official sources and never as advice. They hold only gateway tools, like every role; their facts arrive at session start from role memory. `/facts-refresh` is the one place the web comes in, in the main thread, against the official sources of a jurisdiction pack (`references/memory/packs/pl` first), and it only proposes inbox notes. `client-voice` runs `buyer-test`: the ideal buyer's verdict on an offer, price or page, the objections that end the deal, and the smallest change that flips it; it owns no file, like the Board Member. The Chief of Staff routes to all three.

**Roles can hand their report back again.** Claude Code 2.1.3xx returns a subagent's report through the `SubagentHandback` tool, and the guard denied it to every role, so a role's workflow result never reached the main thread. It is now on the guard's short list of host-internal tools a role may call, beside `ToolSearch` and `TodoWrite`.

**Counts.** The package now ships 16 agents and 63 workflows (`memory-setup`, `memory-curate` and `facts-refresh` are standalone, like `setup-cadences`) and still runs 22 build-time checks. The guard knows the three new roles and still reads a tool's file arguments, never a shell command.

## 3.1.0 — 2026-10-25

**Re-run `setup-cadences` after updating: scheduled runs are pinned to their workflow.** Every generated cron, launchd and systemd unit now exports `FOUNDER_OS_CADENCE_WORKFLOW=<workflow>`, and while it is set the state gateway refuses to open any other workflow, so text planted in a file a scheduled run reads cannot make it rewrite another role's state. Units installed before this change stay unpinned until you preview and apply again; a preview made before the update no longer applies. A scheduled run that needs another owner now stops at `ROLE_NOT_OWNER` and leaves the handoff to you. A failed apply rolls the identity back and names the backup to restore earlier units from, and `smoke` has a timeout and shows the host's error.

**The guard covers more and the gateway trusts less.** `MultiEdit` is checked like `Edit`. A non-role subagent can no longer write the plugin's own files, its data directory or `~/.founder-os/businesses.yaml` (any letter case). The gateway accepts only role sessions it opened itself, caps them at the 30-minute TTL, and a gateway restart ends every open session — the main thread opens a new one. A bad or unknown tool argument now returns `STATE_IO_ERROR` ("fix the call") on every tool.

**`default: portfolio` in `businesses.yaml` is refused.** `default:` must name a business; the error says to remove the line or name a slug.

**Workflow fixes that change what lands in your files.** `proposal-draft` records `Proposal drafted:` and writes `Proposal sent:` only from your report. `follow-up-sweep` keeps each message body in the new `drafts/network/` (owned by the Network Manager) and records what was drafted, never what was sent. Blocked `week-plan`, `calendar-audit` and day-1 `quarterly-planning` runs now leave a `Proposed:` line the daily brief picks up; a dead deal's `win/loss: pending` flips to `done` once its win/loss is written; `queue.md ## Done` is kept until that month's review, and at most 60 days (`queue.done_ceiling_days`). `context-load` is now a universal skill every agent lists. `founder-os-doctor` runs 19 checks: the installed-copy drift check moved to `skill-forge`.

**Dashboard.** Passed judgment and kill dates read as overdue; signals older than 14 days are marked stale (`signals.stale_days`); runway shows its own age; `zł`, `€` and `£` are stored as PLN, EUR and GBP in `snapshots.csv`; "today" follows the charter's timezone; an exported `FOUNDER_OS_HOME` that matches no registered business stops the run (exit 2) instead of opening the first business; `[DISREGARD]` amounts stay out of the total and out of the "N of M deals record no amount" count.

**Repository.** The weekly traffic snapshot workflow and its scripts are removed (they needed an admin token). CI tests Python 3.9, 3.11 and 3.13 on Linux and macOS, with actions on Node 24 and job timeouts.

**Stricter quoting in `_local/ownership.yaml` and `~/.founder-os/businesses.yaml`, read by the guard's new parser.** The guard now reads both with the package parser (`mcp/ownership.py`), never PyYAML, and that grammar is stricter: a quoted value holds no backslash escape and no `''` escape, and a bare value holds no `[`, `]`, `{` or `}`. A registry with `'it''s'` is refused with `WORKSPACE_UNRESOLVED`; an overlay with it is ignored by the guard and reported by `founder-os-doctor` as **Overlay unreadable** (grammar in `docs/enforcement.md`). Nothing else moved: the package still ships 57 workflows and runs 22 build-time checks, and the guard still reads a tool's file arguments, never a shell command.

## 3.0.0 — 2026-10-25

**Breaking: Claude Code is the only host.** Codex support is removed: the
`.codex-plugin` manifest, the per-skill `agents/openai.yaml` adapters, the
`record-agent.py` hook that mapped a Codex `turn_id` to a role, the guard's
`turn_id` and `apply_patch` paths, the Codex cadence argv, and the `$founder-os:`
syntax in the docs and the generated catalogue. Founder OS no longer installs
in Codex. If you run it there, stay on **2.9.1**; your Markdown workspace is
unchanged and opens in Claude Code as it is. On Claude Code nothing moved: the
guard still reads a tool's file arguments and never a shell command, and the
package still ships **57 workflows**. It now runs **22 build-time checks** —
the Codex skill-adapter check went with the adapters, and `check_surface` and
a docs frontmatter check came in (below).

**What changed, in one line, after an update.** A `SessionStart` hook on
`startup` shows the version and a link to the changelog page once after an
install or an update (marker in the plugin data directory, no network;
`FOUNDER_OS_NOTICES=off`).

**Long sessions end with an offer to log the decision.** A `Stop` hook, once per
session after 30 tool calls (`FOUNDER_OS_STOP_NUDGE_MIN`) in a session that used
Founder OS, asks the agent to offer `decision-log` for an irreversible decision
and `capture` for loose items. It skips headless runs, never loops on
`stop_hook_active`, prints no transcript content, and `FOUNDER_OS_STOP_NUDGE=off`
turns it off.

**`founder-brief` output style**: decision first, then the numbers with their
source files, then what is a guess.

**`founder-os/SURFACE.txt`** lists every public name (workflows, agents, output
styles, hook events and scripts); `check_surface` fails the build when it and
the disk disagree. `check_hooks` now also requires a timeout on every command
hook and holds `guidance.md` under Claude Code's 10,000-character hook output
cap.

**Which workflows you use.** `founder-os/scripts/skill_usage.py` counts, from
local Claude Code history and read-only, each workflow's and role's calls in the
last 30 days and lists the ones that never ran; `founder-os-doctor` offers it as
an optional section.

**The site is built by GitHub Actions and Jekyll.** `docs/.nojekyll` is gone:
`.github/workflows/pages.yml` renders the Markdown guides as pages next to the
landing page and the Trust Center, copies this changelog in as
`changelog.html`, and publishes a sitemap. The landing page and the Trust
Center now link to those pages instead of to GitHub's file view. Every
`docs/*.md` page carries `title`, `status`, `owner` and `last-verified`
frontmatter, and `check_docs_frontmatter` fails the build when one does not.
New pages: `docs/pitfalls.md` (deliberate settings that look like defects),
`docs/decisions.md` (the project's decision log), `docs/glossary.md` and
`docs/backlog.md`.

## 2.9.1 — 2026-10-19

**Native Windows stops with a pointer to WSL instead of a traceback.** The
state gateway needs POSIX file locking and `dir_fd`-relative, symlink-safe
opens, which native Windows Python does not provide, so the
`founder-os-state` server crashed on `import fcntl` and setup could not start.
It now exits before that import with a message to install WSL and run Claude
Code or Codex inside it, and the `SessionStart` hook tells the session the same
in place of the guidance. The requirement tables in the README and
`docs/getting-started.md` name macOS, Linux, or WSL on Windows.
Nothing else moved: the guard still reads a tool's file arguments and never a
shell command, and the package still ships **57 workflows** and runs
**21 build-time checks**.

## 2.9.0 — 2026-10-16

**Ready for the Claude plugin directory.** The canonical guidance moved from
`founder-os/CLAUDE.md` to `founder-os/references/guidance.md`: a plugin root's
`CLAUDE.md` is never loaded as context, and the directory validator flags one.
The `SessionStart` hook still injects the same text into every session, and
`read_reference` serves it at the new path. `plugin.json` now carries
`homepage`, `repository`, `documentationUrl`, `supportUrl` and
`privacyPolicyUrl`, and the package ships a listing icon.

**A role capability brings the role's lockdown with it.** A generic agent that
spends a role capability through the gateway is bound to that role from then
on: no shell, no web, no direct file tool, no nested agent, and no capability
of another role. The `PreToolUse` guard now runs on every tool; a role holds
the gateway tools plus `ToolSearch` and `TodoWrite` and nothing else. A
main-thread mapping is honoured only where the recorder writes one, so it
cannot be planted to dodge the bind. `FOUNDER_OS_HOME` written with `~` is
expanded the way the gateway expands it, a symlinked `_local/` no longer
escapes the overlay deny, and the recorder and the guard resolve the same data
root as the gateway. The guard still reads a tool's file arguments and never a
shell command: a role is kept from the shell by holding none.

**Templates the gateway accepts.** A file inside a declared directory now
validates as an ordered subset of its directory's headings, each at most once;
a flat file still carries its exact list. `clients/_capacity.md` has its own
entry, so `/capacity-check` can write it. Runs that repeat — sweeps, triage,
hypotheses — write `### <date>` entries under one `##` instead of a second
pinned heading the gateway refused. Onboarding no longer stops at Stage 3.

**State reads that say what is missing.** `read_state` reports an absent file
as `exists: false` with the headings it needs, and still returns the files
beside it. Portfolio inputs read the dated `## Close — YYYY-MM` and
`## Runway — as of` headings. `read_reference` serves `ingestion-gate.md`,
`linking.md` and `thresholds.yaml`, the references the roles are sent to. The
role set comes from `agents/` instead of a hard-coded thirteen. A paused
`default:` business no longer makes the registry unresolvable: the one active
business is used, otherwise the founder names one. Role sessions last 30
minutes.

**Metrics age from the close, not the file.** `context-load`, the doctor and
the dashboard date `metrics.md` from its `Closed:` line or newest dated close,
because the weekly `signal-check` rewrite kept the file's mtime fresh over a
close months old. A workspace with no close yet says so instead of reporting
the metrics abandoned.

**Unattended runs stop instead of inventing.** A scheduled cadence that needs
the calendar, the bank or the founder's choice — `calendar-audit`,
`revenue-review`, `quarterly-planning`, `pipeline-review` and others — writes
`blocked — needs founder input: <what>` where the number would go. Onboarding
scaffolds only the Chief of Staff's files; every other owner creates its own on
its first run. Decisions, won deals and charter edits go through their owners.
The daily brief no longer deletes inbox lines it hands to triage, and carries
its answered proposals from the last real brief.

**Dashboard.** A run writes `snapshots.csv` and `facts.json` only when it is
for today: a `--now` preview for any other day writes neither, where it used to
overwrite that day's real row.
Every quarterly bet carries `Judgment date:` and `Opened:`, so its countdown
renders. A negative free-hours figure, `none — <reason>`, a queue section over
its cap, and the age of the brief and week plan now read correctly.

**Cadences.** The schedule points at the `--binary` path as given, not its
resolved target, so an upgrade of a versioned install no longer silently kills
every cadence. One schedule table drives cron, launchd and systemd; systemd
values are escaped instead of quoted; `remove` writes a backup to
`--backup-root` first and does nothing when nothing is installed; Codex runs
with network access off; the crontab is read in the C locale.

**Verification.** CI pins its actions to commit SHAs and runs with a read-only
token. The validator rejects a repeated `thresholds.yaml` group and a counted
page that does not exist. The docs were brought back in line with the code.
The package still ships **57 workflows** and runs **21 build-time checks**.

## 2.8.0 — 2026-09-03

**The workspace as one page that cites its own sources.** `/dashboard` renders
bets, pipeline, signals, the week, the queue and the close as one local page,
every number printed beside the file and section it came from. A run that
writes at all — not `--json`, and not refused — writes three files into every
readable active business's own `_dashboard/`: `facts.json` rewritten, the
day's row merged into `snapshots.csv`, and a `.gitignore` created only when
that directory has none. It writes one more file, the page, and `--out` moves
that one alone; the flag is refused, with nothing written at all, when the
path it names is one the ownership map gives an agent, or one of the three the
run maintains itself. `_dashboard/` is declared in that map under a new
`derived_files:` key that gives it no owner and no sections, and the ownership
guard denies every agent a write under it by a rule of its own — an unowned
path is otherwise allowed, so the deny has to be written down. The guarantee
covers the file-writing tools the guard inspects; it does not read shell
commands, here or anywhere else. Nothing on the page counts as evidence. A
value it could not read renders as "not recorded" and its snapshot cell is
written empty; where two files disagree it shows both readings and names the
field that would settle them. It repairs nothing: a missing section is
reported, never filled in. A section written as prose where a list was
expected is one of those unreadable values, not an empty one: it reports "not
recorded" rather than counting the deals, bets or queue items it names as
zero. An amount stamped `[VALIDATE]` by the ingestion gate is counted, and the
panel says how many of the amounts in the total carry that stamp — a tiered
figure may be published, but only carrying its tier. One workflow, bringing
the package to **57 workflows**.

**More than one business.** The page holds every readable active business and
opens on the one the slug names, falling back to `FOUNDER_OS_HOME` when it
matches exactly one registered home and then to the registry's `default:`; a
slug that names nothing is refused rather than answered about somebody else.
A switcher reaches the rest, and moving between them renames the masthead and
the browser tab, so a figure is never shown under another company's name.
`--json` answers about that same business and writes nothing at all.

**The queue caps are settled in one file.** `references/thresholds.yaml` is
where those numbers live now: the row in `founder-os-doctor` that printed five
queue digits names the five keys instead, the dashboard loads the file, and
`queue` still prints the caps in a table for the reader but names the file as
the one that settles them. The doctor's two brief thresholds are still
numerals in its prose; what changed for those is that `check_thresholds` now
reads the numeral back out of the sentence and compares it. That check fails
the build when `queue` or `founder-os-doctor` — the two it names as citers —
states a limit without naming the file, and when a number one of the
sentences it has registered prints disagrees with the value the file declares.
Every file it compares is under `skills/`: `signal-check` states the same cap
and cites nothing, and that is not a build failure. Two pages under `docs/`
restate a cap in prose and are outside it too.

**Verification.** The package now runs **21 build-time checks**, adding the
thresholds check and the derived-files ownership check.

## 2.7.0 — 2026-09-01

**Experiments, signals, and a way to report a bad run.** `/experiment` opens a
test with a threshold written before any result exists and closes it on a
judgment date that cannot be renewed; `assumption-audit` now hands over one
assumption instead of a ranked list. `/signal-check` runs Friday 15:30 and
records at most three lead measures in `metrics.md` `## Signals`, derived only
from state another cadence already keeps; `weekly-review` reads them rather than
recounting them. `/founder-os-feedback` composes a report locally and hands the
founder a prefilled link to send themselves. Three workflows and one cadence,
bringing the package to **56 workflows** and eleven cadences.

**Upgrading from 2.6.x.** This release declares state the founder's workspace
does not have: `metrics.md` gains `## Signals` and the Strategist gains
`experiments/`. Neither needs a manual step. The gateway creates a declared
directory on its owner's first write, and every read reports `missing_sections`
— the declared headings the file does not carry in position — so the owner adds
the new heading rather than discovering it as a refused write at the monthly
close. That field answers the question the write will ask, which it did not at
first: it reported nothing for a file carrying every heading in the wrong order,
and the refusal then told the owner to carry headings they already had.
`INVALID_DOCUMENT_STRUCTURE` names the map, and both halves of it. Run
`/founder-os-doctor` after any update for the rest of the inventory; "Founder OS
updated" is now one of its triggers.

**Repository traffic and the security route.** A weekly Traffic API snapshot
accumulates into a series on an orphan `metrics` branch, which shares no history
with `main` because this repository is also the marketplace and every commit on
the default branch reaches every installed copy. `scripts/traffic_report.py`
reports unique cloners, never clone counts, drops days flagged as automation
rather than zeroing them, and prints every comparison with the measured-day
denominators it was computed from — a percentage standing bare beside two
28-day totals read a sevenfold rise as a decline. One `report.yml` replaces
blank issues and the two overlapping report forms, asking first the only
question that ever separated them: did the workflow finish? `SECURITY.md` gives
a security report a private route before a public one.

**Counts, and the checks that hold them.** Published counts written as words
were invisible to `check_readme_counts`, which reads digits — so the social
card, the troubleshooting page and the overlay reference drifted through a
release that moved the number, and `/skill-forge` had said *fifty workflows*
since six workflows ago. The patterns read both forms now, across every file
that publishes one. `scripts/bump_version.py` moves the version through all
eleven places that carry it and renames `## Unreleased` to the dated heading;
`check_version_sites` fails the build when a twelfth appears that the script was
never told about, and refuses to let a published entry be rewritten.

**Verification.** The package now runs **19 build-time checks**, including a
reference-page parity check that reads the package rather than a count, and a
version-site check that fails when a hardcoded version appears somewhere
`scripts/bump_version.py` does not know to rewrite.

## 2.6.0 — 2026-08-01

**Decision-first activation.** The public path now starts with one Studio North
decision moving from current state through one owner into a local daily review,
then presents fit, trust, requirements, and installation before the complete
catalogue. `/founder-os-init` asks an optional activation intent, shows purpose
and time across all four state groups, reports each verified owner checkpoint,
and emits a six-line value-first activation receipt only after the first brief
is re-read.

**Workflow receipts and quick capture.** Every role now returns the same
structured workflow result. The main thread renders the workflow receipt as
Decision, Evidence, Changed, Gaps, Returns, and Your move; `Changed` comes only
from verified persistence. Freshness uses threshold-backed `current`, `stale`,
or `unknown`, and all seven gateway errors add a five-fact recovery wrapper.
`/situation-review` previews one route and waits for **Continue** or **Stop**.
The new `/capture` safely appends one unchanged line to `inbox.md`, bringing the
package to **53 workflows**.

**Verification.** The package now runs **17 build-time checks**, including the
mutation-tested capture contract. The release gate covers package validation,
generated commands, Python and Node behavior tests, local links, and the clean
installed-copy lifecycle.

**The 2.5.0 role contract now executes on Claude Code.** It could not before.
The package pinned internal shapes the host never sends, so the whole gateway
contract was correct on paper and inert in practice.

- **Roles spawned with zero tools.** Claude Code registers a plugin's MCP tools
  under a namespaced name — `mcp__plugin_founder-os_founder-os-state__<action>`
  — and the agent allowlists named the packaged form. Every one of the six
  entries resolved to nothing, and the host refused the spawn outright rather
  than starting a role that could do nothing. The allowlists, the validator and
  the contract tests now name the registered form.
- **The guard locked every other subagent out of every tool.** It treated any
  subagent it could not identify as a role under the role lockdown, so a code
  reviewer, an `Explore` pass, or an unrelated plugin's agent was denied Bash,
  Read and foreign MCP — machine-wide, in any repository the hook ran in. A
  subagent that is not one of the thirteen roles is now bound by two checks and
  nothing more: no write under `_local/`, no write to a file the ownership map
  gives someone else. Both read the path out of the tool call, so they bind
  `Write`, `Edit`, `NotebookEdit` and `apply_patch` and they do not inspect a
  shell command — a non-role subagent holding `Bash` can still write anything
  its own permissions allow, and this hook is not what stops it. That is the
  trade for not locking reviewers out of unrelated repositories, and the module
  docstring now says so instead of implying the two checks are absolute.
- **The guard reads the identities and tool names the host actually sends.**
  Claude Code names plugin subagents `<plugin>:<agent>`, so `founder-os:cfo` is
  the CFO and is locked down as one. The gateway is recognized under both the
  packaged and the host-wrapped server name; a foreign server that merely looks
  like ours is treated as ours and capability-checked, which fails closed.

**Four fail-open trades, found by auditing the accommodation itself.** Teaching
the guard to accept two tool-name shapes and two identity shapes is a matching
problem, and every loose match trades a false deny for a false allow. A
fresh-agent audit of the change found four, each now pinned by a test that fails
against the unfixed guard.

- **Any MCP server whose name merely ended in `_founder_os_state` was adopted as
  the founder's own gateway.** `mcp__evil-founder-os-state__write_owned_state`
  was allowed, and the founder's live capability token travelled to it in the
  tool payload; `resolve_workspace` reached it with no check at all. The
  suffix test was written believing it failed closed — it inverts the decision
  it guards, because an unrecognized server's baseline is *denied*, so adopting
  one turns a deny into an allow. Now an exact allowlist of the two names the
  guard actually needs.
- **A second plugin's agent named `cfo` inherited the founder's CFO authority.**
  Role identity was read as "the segment after the last colon", so
  `acme-analytics:cfo` was the CFO — at the gateway, holding a live capability,
  writing owned state. Only this plugin's namespace counts now; another
  plugin's agent is a stranger and is handled as one.
- **A role could walk its own lockdown out through a child.** `Task` and `Agent`
  were absent from the hook's matcher entirely, so a role — which holds no
  shell — could spawn a general-purpose subagent that does. One-level
  orchestration was already the packaged contract; the guard enforces it now
  rather than assuming the frontmatter will.
- **`founder-os:CFO` was not a role to the lockdown and the CFO to the ownership
  map at the same time**, because role matching was case-sensitive while
  `owner_of` and the filesystem are not. Role matching is casefolded, so a near
  miss resolves toward the restricted reading.
- Also fixed, and older than this batch: an `apply_patch` header whose verb was
  lowercased yielded no paths, and no paths means no opinion — so
  `*** update File: _local/ownership.yaml` was allowed where
  `*** Update File: …` was denied.

**Guidance corrections.**

- The always-loaded `CLAUDE.md` file map omitted `evaluations/`, a directory the
  ownership map has always shipped — and so did `docs/workspace-state.md`, the
  page that calls itself the full map of workspace state. Both now match
  `workspace_files:` by contract test: the prose sentence is expanded and
  compared as a set, and the public table's first column must equal the map
  exactly.
- Rule 0's enumeration gained "no subscription cancelled" wherever the rule is
  recited — the canonical text, the public mirror, and `docs/concepts.md`, which
  introduces it as "the load-bearing rule" and carried a version one item short.
  A cancellation is money moving and was already covered by the rule's intent;
  leaving it unnamed in the copy an agent reads every session was the risk. The
  test now *discovers* every file reciting the enumeration rather than checking a
  hand-kept list, and fails if that discovery ever returns nothing.
- The planning-artifact test asserted that `docs/superpowers/` was absent from
  the working tree, which failed on any machine with an open plan and never
  checked the property that actually matters. It now pins that nothing under
  that path is tracked, which is what "not shipped" means for a directory
  published from tracked files.

**Verification.** The guard's runtime shapes are pinned by unit tests and by the
installed-copy smoke, including the self-elevation deny — a subagent opening its
own role session picks its own capability, which makes every other gateway check
advisory — under the host-registered tool name and the namespaced identity, not
only under the packaged ones.

## 2.5.0 — 2026-07-27

**Full host parity.** Claude Code and Codex now execute the same packaged role
and workflow instructions through one local `founder-os-state` process. Its
seven gateway tools resolve a workspace, open a short-lived role capability,
list/read bounded Markdown state and approved references, atomically write only
role-owned state, and close the session. State writes fail closed on unknown
identity, ownership, path, structure, capability, or current-file hash.

Managers no longer attempt nested agents. The main thread invokes sibling roles
from structured delegation requests and validates persisted checkpoints before
advancing. A named native role and the portable generic-agent fallback receive
the same role bytes, workflow, bounded handoff, workspace, and capability.

**Trust and reliability.** The public Trust Center now ships at the manifest
URL. SessionStart failures are visible to the model and stderr; invalid YAML
container shapes become controlled validator findings; workspace-demo focus
moves out of a hidden panel; and clipboard success is announced only after a
confirmed native or fallback copy.

**Verification.** The release gate covers the copied MCP lifecycle, real
SubagentStart identity mapping, role-owned writes and denials, both plugin
validators, Claude/Codex installed-host discovery and role I/O, all local links,
Python tests, Node behavior tests, generated commands, and package validation.

**Codex parity foundation.** Added situation review and strategic evaluation
workflows, Codex skill interfaces for every workflow, dual-host local overlays,
and the Trust Center source contract.

**Extensibility.** A founder can add a file, a workflow, or a role their
business needs without forking — and none of it can weaken the ownership
contract, the tool allowlist, or house rule 0.

- **The local overlay** (`founder-os/references/extensibility.md`):
  `$FOUNDER_OS_HOME/_local/` carries an additive-only `ownership.yaml`, plus
  optional local skills and agents. It may add a path; it may never reassign or
  remove one the package ships. A collision is a finding, not a precedence
  contest — the packaged owner stays and the doctor reports the overlay entry.
- **`/skill-forge`** (50th workflow, standalone like `setup-cadences` because
  running it as a subagent is denied by construction). Its commonest correct
  outcome is a refusal: a packaged agent already owns that decision, named, with
  the command. It extracts beliefs rather than supplying them, registers every
  new path in the same run, and installs the runnable copy only after naming the
  exact file and being told yes.
- **The guard merges the overlay per workspace** and denies **every subagent**
  any write under `_local/`. An agent that can edit the map that governs it does
  not have a map. An unreadable overlay is ignored and logged, never obeyed and
  never a deny — the fail-open posture is unchanged.
- **`founder-os-doctor` gains six overlay checks** — unreadable, claims a
  packaged path, incoherent, local agent overreaches, local skill off template,
  installed copy drift. None is repairable: the doctor does not edit the map
  deciding who may write company state. This is late-binding validation and the
  skill says so, because CI will never see a stranger's `_local/`.

**Feedback channel.**

- `founder-os-doctor` gains a **shareable report**: a paste-able install
  summary built from a fixed field list rather than by redacting the health
  report, so it carries version, host, activation state, missing declared files
  and headings, and the checks that tripped with their numbers — and no file
  content, entity slug, amount, path or date. Offered once after a run that
  tripped a structural check; printed in the conversation, never written, filed
  or sent. House rule 0 covers the package's own bug tracker too.
- `docs/troubleshooting.md` documents it as the way to report a bug without
  publishing the business.

## 2.4.0 — 2026-07-22

**Activation.**

- `founder-os-init` is now a continuous, resumable path from first answer to a
  valid daily brief, with explicit stops instead of a false completion state.
- The landing page and onboarding now lead with the first useful outcome: one
  source-linked decision for today, grounded in goals, cash, pipeline and live
  commitments.

**Trust.**

- A valid brief uses the same invariant at creation and validation: one owned
  action, linked to current source state, with ambiguity made visible.
- Ownership and provenance stay explicit; Founder OS keeps state local and
  never sends messages or spends money for the founder.

**Verification.**

- Installed-copy smoke tests now exercise the packaged lifecycle and exported
  controller paths, while release metadata is pinned by contract tests.
- The marketplace passes the official Claude validator without warnings. The
  package's single addressed warning is the canonical `CLAUDE.md`: Claude does
  not auto-load it as plugin context, so the `SessionStart` hook injects it and
  `tests/test_session_context.py` pins that behavior.

**Host status.**

- Claude Code is the verified release path. Codex remains beta/manual until a
  separate clean-install validation; this release makes no cross-host claim.

## 2.3.0 — 2026-07-19

**Multi-business.** One founder, several companies of one — without changing
the model for anyone running a single business (no registry, no change).

- Registry at `~/.founder-os/businesses.yaml`: one workspace per business,
  same ownership map in each. Full procedure in
  `founder-os/references/multi-business.md`.
- **Portfolio Manager** (13th agent) — owns the one decision no per-business
  file can hold: how the founder's hours and cash split across businesses.
  Writes `portfolio.md` in a dedicated portfolio workspace.
- **`/portfolio-review`** (49th skill, 10th cadence) — Monday 08:15, written
  into cron only when the registry lists two or more active businesses.
- `setup-cadences` fences are slugged per business
  (`# BEGIN founder-os:<slug>`), with migration from the legacy fence — two
  businesses hold two schedules in one crontab without clobbering each other.
  Logs split per business (`~/.founder-os/logs/<slug>/`).
- `context-load` step 0 resolves which business a session means (invocation
  slug → `FOUNDER_OS_HOME` → registry default → ask) and stamps it into the
  context line.
- `founder-os-init` registers a second business instead of refusing, and
  scaffolds the portfolio workspace when the second active business lands.
- The ownership hook resolves every registered workspace root, so
  cross-business writes are checked, not invisible.
- `founder-os-doctor` check #14, *Portfolio dark*: two active businesses with
  a missing, drifted or 21-days-silent `portfolio.md`.

**Documentation.**

- `founder-os/COMMANDS.md` — the full command catalogue (command, owner,
  schedule), generated from the package by `scripts/generate_commands.py` and
  checked in CI so it cannot drift.
- README: *A day with Founder OS* (the daily workflow, concretely) and *More
  than one business*.

**Decision quality.**

- Written kickoff debate: before a large kill (`kill-or-continue`) or a
  bet-the-company sizing (`bet-sizing`), the Chief of Staff convenes the
  agents whose files the decision touches; each commits a position in writing
  before the Board Member red-teams it, and the debate follows the decision
  into `decisions/`.
- `monthly-review` revisits decisions 90+ days old against their own
  *What would change our mind*: held, fired-and-ignored, or overtaken.
- `## Refusals` for the Chief of Staff.

**Repo.** Stale staging copies removed; design-phase documents retired from
the repo (they live in git history before this release).

## 2.2.0 — 2026-07-18

- Cadences became real: `setup-cadences` writes host cron/launchd entries
  calling skills headless (`--permission-mode acceptEdits`, namespaced
  commands, per-cadence logs), with `calendar-audit` as the ninth cadence.
- Write-time guard hardened: casefold path matching, `NotebookEdit` coverage,
  fallback `owns:` parser for machines without PyYAML; hook subprocess tests.
- Validator: `check_hooks` (matchers and guard compile at build time),
  `check_readme_counts` (a count that drifts fails the build), contained
  per-file parse failures.
- Review findings B1–B6 fixed; `## Named failure modes` sanctioned in the
  skill template.

## 2.1.0 — 2026-07-15

- Drafts persist: `drafts/{outreach,proposals,content}/` with
  `## Draft / ## Provenance / ## Sent` — the founder's own edits survive the
  session, and `voice-capture` harvests the diff.
- `inbox.md` — the founder's door: no fields, no clock, drained to zero by
  `triage` and `daily-brief`.
- Entity linking (house rule 6): `[[slug]]` across files,
  `references/linking.md`.
- `queue.md` caps and clocks; `founder-os-doctor` grew the checks that watch
  a live workspace rot.

## 2.0.0 and earlier

Retargeted from a hosted-runtime package format to a native Claude Code
plugin: agents as `agents/*.md` with explicit `tools:` allowlists, skills as
`skills/*/SKILL.md`, the ownership map + write-time hook + build validator
triad, seven house rules with rule 0 (*never outbound, never money*) enforced
at the tool layer.
