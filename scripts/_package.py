"""Shared package metadata and Markdown frontmatter parsing."""
import re

import yaml

SYSTEM_SKILLS = {"founder-os-init", "founder-os-doctor", "context-load",
                 "guardrails", "state-integrity", "ingestion-gate",
                 "setup-cadences", "skill-forge", "dashboard"}
UNIVERSAL_SKILLS = {"guardrails", "state-integrity", "ingestion-gate",
                    "context-load"}
# Skills that belong to no agent by design, because running them as a subagent
# is denied by construction. setup-cadences edits the founder's crontab;
# skill-forge writes `_local/` and installs outside the workspace, and the
# ownership guard denies every subagent that directory (extensibility.md);
# dashboard writes `_dashboard/`, a `derived_files:` path the guard denies by a
# rule of its own. Not by the ownership baseline: an unowned path is *allowed*
# there, which is why the deny has to be written down the way `_local/`'s is.
# It covers the file-writing tools the guard inspects, never a shell command.
# memory-setup, memory-curate and facts-refresh write the founder's own vault
# and ~/.founder-os/memory.json, outside every workspace, and facts-refresh
# reads the web: no role may hold either, so they run in the main thread.
STANDALONE_SKILLS = {"setup-cadences", "skill-forge", "dashboard",
                     "memory-setup", "memory-curate", "facts-refresh"}


def parse_frontmatter(path):
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.S)
    if not m:
        raise ValueError("%s: missing YAML frontmatter" % path)
    data = yaml.safe_load(m.group(1))
    if data is None:
        data = {}
    elif not isinstance(data, dict):
        raise ValueError(
            "%s: YAML frontmatter must be a mapping or null (got %s)"
            % (path, type(data).__name__)
        )
    return data, m.group(2)
