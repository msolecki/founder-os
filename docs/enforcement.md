---
title: "Ownership and enforcement"
status: current
owner: Mateusz Solecki
last-verified: 2026-10-25
---

# Ownership and enforcement

"Every file has exactly one owner" and "no agent sends" are not promises left
to prose. They are enforced by a canonical map, the local state gateway, host
hooks, and a build validator. The gateway is the authoritative write boundary.
Hooks are defense in depth and explicitly not a security sandbox.

## The four layers

| Layer | File | When | Catches |
|---|---|---|---|
| Canonical map | `references/ownership.yaml` | Every build and write | Who owns each path and which `##` sections that document may contain. |
| Local gateway | `mcp/founder_os_state.py` | Every role state call | Unsafe paths, invalid/expired capability, wrong owner, stale content, invalid structure, and I/O failure. |
| Host hooks | `hooks/*.py` | Session start and role tool calls | Missing context, role identity, direct file/outbound access, self-elevation, and capability-role mismatch. |
| Build validator | `scripts/validate_package.py` | CI / before merge | Incoherent manifests, adapters, roles, tools, sibling orchestration, skills, ownership, sections, beliefs, hooks, and public counts. |

The validator proves the package is internally coherent. The gateway enforces
the actual read or write against the workspace and session that were resolved
for this run. The host hook prevents a known role from bypassing that gateway
through a direct file, shell, web, or unrelated MCP tool.

## The authoritative state gateway

Claude Code starts one local stdio process named `founder-os-state`. It exposes exactly eight actions:

- `resolve_workspace`
- `open_role_session`
- `list_state`
- `read_state`
- `read_reference`
- `read_portfolio_inputs` *(portfolio sessions only)*
- `write_owned_state`
- `close_role_session`

A role's own `tools:` allowlist is narrower than the server: six of these, since
no role may call `open_role_session`. `portfolio-manager` alone also holds
`read_portfolio_inputs`.

The main thread resolves one workspace and opens a short-lived role capability.
That capability is bound to the resolved workspace, role, workflow, and
orchestration correlation id. A specialist uses it directly; the main thread
does not write the specialist's file on its behalf.

`write_owned_state` fails closed before mutation when any authority is unknown.
It rejects paths outside the workspace and everything under `_local/`, resolves
the canonical owner, validates the document's required headings, and requires
either create-only state or the SHA-256 observed by the preceding read. It then
writes and fsyncs a temporary file beside the target and atomically replaces
the destination. The journal stores only metadata and hashes, never business
content, prompts, or the raw capability.

Failures use one stable code and one recovery action:

| Code | Meaning |
|---|---|
| `WORKSPACE_UNRESOLVED` | No unique business workspace; ask, then make no read or write. |
| `ROLE_SESSION_INVALID` | Capability missing, expired, closed, forged, mismatched, or minted before the gateway last restarted; return to the main thread. |
| `PATH_OUTSIDE_WORKSPACE` | Path or symlink escaped the bounded root; refuse without guessing another path. |
| `ROLE_NOT_OWNER` | The role does not own the target; hand off to the canonical owner. |
| `STALE_WRITE` | The file changed since read; re-read, reconcile, then retry once. |
| `INVALID_DOCUMENT_STRUCTURE` | Required headings or lifecycle shape are absent; a flat file carries exactly the headings `ownership.yaml` declares for it, in that order and no others; a directory member carries an ordered subset of its directory's declared vocabulary, each heading at most once and none undeclared (a ` — <suffix>` after a declared name is allowed in both). A read reports `missing_sections` — the declared headings the file does not carry in position — before the write is attempted. |
| `STATE_IO_ERROR` | A bounded filesystem operation failed; preserve the original and surface the error. Also every tool's code for a bad or unknown argument: fix the call, do not retry it unchanged. |

## What the host guard does

`ownership-guard.py` runs for every tool call. Claude Code supplies
`agent_type` on a subagent's call; a call carrying no identity marker at all is
the founder's main thread. The guard and the gateway keep their state in
`CLAUDE_PLUGIN_DATA`, and both fall back to `~/.founder-os/plugin-data`.

The guard reads `references/ownership.yaml` and a workspace's
`_local/ownership.yaml` with the gateway's own parser, `mcp/ownership.py`,
loaded by path, so it enforces the same map with or without PyYAML installed.
`owns:` and `derived_files:` are parsed independently, so a broken `owns:` does
not switch the derived deny off. The grammar the guard reads, for both files
(`read_key`):

- `owns:` and `derived_files:` as column-0 block keys, optionally followed by a
  ` #` comment;
- under `owns:`, `  agent:` at two spaces and `    - path` at four; under
  `derived_files:`, `  - path` at two;
- each value bare (no `[`, `]`, `{`, `}`; a ` #` comment after it is dropped)
  or quoted with `'` or `"` at both ends, holding neither its own quote mark
  nor, in double quotes, a backslash — no escape is ever decoded, so `'it''s'`
  is refused.

What it ignores: blank and comment lines, one leading `---`, every other
top-level key with its block, and every other top-level `key: scalar` line
(`version: 2`). What makes it ignore the key it asked for: anything else inside
that key's block (tabs, other indents, flow lists, a value written inline as
`owns: {}`, a duplicate), a column-0 line that is no key, an indented line
under a scalar key, or a second `---`. A key it cannot read is logged and
ignored: less coverage, never a deny, and never a change to the role lockdown,
which does not read the map.
Guard, gateway and validator match paths with the same two functions
(`owner_key`, `derived_entry`), casefolded: the guard denies `Goals.md` as
`goals.md`, and the gateway grants a write only to the map's own spelling.

For a known packaged role, the guard:

1. denies `Read`, `Write`, `Edit`, `MultiEdit`, `NotebookEdit`,
   `NotebookRead`, `Glob`, `Grep`, and `LS` so role state cannot
   bypass the gateway;
2. denies shell, web, nested agents (`Task`, `Agent`), and every
   non-Founder-OS MCP tool under house rule 0;
3. permits only the eight known local gateway actions plus the host-internal
   `ToolSearch` (which a role needs to load its deferred gateway tools on
   Claude Code), `TodoWrite`, and `SubagentHandback` (how a subagent returns
   its report to the main thread), and denies any other tool it does not
   recognize;
4. denies `open_role_session` to subagents so they cannot mint or elevate their
   own authority; and
5. requires a live capability whose role matches that identity — a persisted
   session record whose expiry is no later than now plus the gateway's 30-minute
   session TTL (the gateway also refuses any capability its own process did not
   mint, which the guard, a separate process, cannot see).

A generic fallback (`general-purpose`, `default`) may spend a live capability
of any role. That gateway call binds the capability's role to the agent's
identity — Claude Code's `agent_id`, else the `session_id`,
which locks every generic agent of that session — and from then on the guard
treats it as that role, with all five rules above. A binding the guard cannot
persist denies the gateway call, and a binding it cannot read denies the tool;
a binding older than 24 hours lapses. A generic call carrying neither
identifier has nothing to bind to: the guard logs it and the capability is
spent unbound, the same fail-open as a call with no identity marker at all.
The lockdown starts at the fallback's first gateway call, so the main thread
dispatches the fallback with the role's gateway-only tool allowlist
(`references/orchestration.md`); before that call, the allowlist and the
instructions are what bind it.

Any other subagent — a reviewer, an Explore pass, a `_local/agents/` agent —
is held only to the ownership, `_local/` and derived-file denies plus a deny on
the files that define the guard (the plugin root, the plugin data directory and
`~/.founder-os/businesses.yaml`), and only for tools that name a path
(`Write`, `Edit`, `MultiEdit`, `NotebookEdit`). Its `Bash` and web tools are its own permission
settings' business, and the gateway refuses it every capability-bound call.

Malformed hook input or a call with no resolvable subagent identity stays out
of the founder's main-thread permission flow. That narrow fail-open behavior is
not role state authority: a known role with an invalid capability, unknown MCP
action, or direct file tool is denied. The gateway remains fail closed
regardless of what the hook can observe.

## What this is not

Hooks are operational policy, **not a security boundary**. Matchers observe host
tool calls; they do not contain an adversarial process. The system therefore
does not rely on the hook alone:

- role frontmatter exposes only the bounded gateway tool surface;
- the host guard rejects direct and outbound tools if an allowlist is loosened;
- the gateway independently binds every state call to a live role capability;
- the ownership and section map is revalidated at the actual write boundary.

There is no shell proxy, arbitrary filesystem browser, delete tool, remote MCP
service, network request, authentication integration, or telemetry in the
gateway. The hook's existence does not make arbitrary local execution safe.

## Sibling orchestration

Subagents never spawn subagents. A manager returns a structured delegation
request containing the role, workflow, workspace id, correlation id, bounded
handoff, and expected persistence. The main thread opens the requested role
session and invokes that role as a sibling.

Where a host exposes the packaged role natively, it may select that role.
Otherwise the generic-agent fallback receives exactly one unchanged role file,
one active workflow, one bounded handoff, and one role capability. The input
bytes and ownership boundary are the same, so host discovery does not change
the business behavior.

## Multi-business and overlays

`resolve_workspace` applies the registry rules before state opens. Every later
gateway action uses the opaque workspace id and server-side canonical path,
never a caller-supplied absolute path. Two active businesses without a unique
selection fail with `WORKSPACE_UNRESOLVED`; the system does not guess.

The packaged ownership map remains authoritative. A business-local
`_local/ownership.yaml` may add paths but cannot reassign packaged paths, and no
role capability may write anywhere under `_local/`. `/skill-forge` runs with
the founder on the main thread because an agent that can edit the map governing
it does not have a meaningful boundary.
