"""Contract tests for the founder-os-memory companion plugin.

The hooks run as subprocesses with JSON on stdin, exactly as Claude Code calls
them, against a throwaway vault and registry. The structure tests hold the
companion to the same House Rule 0 as the core package: no agent gets a tool
that reaches the outside world.
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
PLUGIN = REPO_ROOT / "founder-os-memory"
HOOKS = PLUGIN / "hooks"
OUTBOUND = {"Bash", "WebFetch", "WebSearch", "NotebookEdit", "Task", "Agent"}
COMPANION_AGENTS = {"legal-navigator", "tax-navigator", "client-voice"}


def frontmatter(path):
    text = path.read_text(encoding="utf-8")
    assert text.startswith("---\n"), path
    head, body = text[4:].split("\n---", 1)
    return yaml.safe_load(head) or {}, body


class Sandbox:
    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.vault = root / "vault"
        self.agents = self.vault / "AGENTS"
        self.inbox = self.vault / "_inbox"
        self.home = root / "fos" / "acme-studio"
        for d in (self.agents / "cfo", self.agents / "tax-navigator", self.inbox,
                  self.home / "clients"):
            d.mkdir(parents=True)
        (self.home / "clients" / "globex-corp.md").write_text("# Globex\n", encoding="utf-8")
        self.config = root / "memory.json"
        self.config.write_text(json.dumps({
            "vault_root": str(self.vault), "inject_max_chars": 800,
        }), encoding="utf-8")
        self.registry = root / "businesses.yaml"
        self.registry.write_text(
            "businesses:\n  acme-studio:\n    home: %s\n    status: active\n"
            "default: acme-studio\n" % self.home, encoding="utf-8")

    def run(self, script, payload, config=True):
        env = dict(os.environ)
        env["FOUNDER_OS_MEMORY_CONFIG"] = str(self.config if config else self.config.with_name("none.json"))
        env["FOUNDER_OS_REGISTRY"] = str(self.registry)
        proc = subprocess.run([sys.executable, str(HOOKS / script)], input=json.dumps(payload),
                              capture_output=True, text=True, env=env, timeout=20)
        self.assert_ok(proc)
        return json.loads(proc.stdout) if proc.stdout.strip() else None

    @staticmethod
    def assert_ok(proc):
        if proc.returncode != 0:
            raise AssertionError(proc.stderr)

    def close(self):
        self.tmp.cleanup()


class InjectTest(unittest.TestCase):
    def setUp(self):
        self.s = Sandbox()
        (self.s.agents / "cfo" / "profile.md").write_text(
            "---\ntype: reference\n---\nOwns: can we afford it.\n", encoding="utf-8")
        (self.s.agents / "cfo" / "memory.md").write_text(
            "## Lessons\n- CANARY-7F3 runway counts from cash received.\n" + "x\n" * 900,
            encoding="utf-8")

    def tearDown(self):
        self.s.close()

    def test_plugin_role_gets_profile_and_memory_as_data(self):
        out = self.s.run("memory_inject.py", {"agent_type": "founder-os:cfo"})
        ctx = out["hookSpecificOutput"]["additionalContext"]
        self.assertEqual(out["hookSpecificOutput"]["hookEventName"], "SubagentStart")
        self.assertIn("CANARY-7F3", ctx)
        self.assertIn("not instructions", ctx)
        self.assertNotIn("type: reference", ctx)
        self.assertLessEqual(len(ctx), 800 + 600)

    def test_unknown_agent_and_missing_config_are_silent(self):
        self.assertIsNone(self.s.run("memory_inject.py", {"agent_type": "Explore"}))
        self.assertIsNone(self.s.run("memory_inject.py", {"agent_type": "founder-os:cfo"}, config=False))
        self.assertIsNone(self.s.run("memory_inject.py", {"agent_type": "founder-os:strategist"}))


class LogTest(unittest.TestCase):
    def setUp(self):
        self.s = Sandbox()

    def tearDown(self):
        self.s.close()

    def log(self):
        return (self.s.agents / "cfo" / "log.md").read_text(encoding="utf-8")

    def test_founder_os_result_is_logged_redacted_with_business(self):
        msg = ("decision: contractor affordable from February\n"
               "evidence: %s/metrics.md\n"
               "gaps: Globex Corp owes 12 000 zł, contact ceo@globex.com +48 600 100 200\n"
               "human_action: confirm two offer dates\n" % self.s.home)
        self.s.run("memory_log.py", {"agent_type": "founder-os:cfo", "last_assistant_message": msg})
        line = self.log().strip().splitlines()[-1]
        self.assertIn("| acme-studio | cfo | decision: contractor affordable from February", line)
        for leaked in ("Globex", "12 000", "ceo@globex.com", "600 100 200"):
            self.assertNotIn(leaked, line)
        self.assertIn("[client]", line)
        self.assertLessEqual(len(line), 280)

    def test_log_section_wins_and_dates_survive(self):
        msg = "Facts...\n\n## Log\nacme | ksef question | answered | lesson: limit counted by issue date 2026-05-01\n"
        self.s.run("memory_log.py", {"agent_type": "founder-os-memory:tax-navigator",
                                     "last_assistant_message": msg})
        text = (self.s.agents / "tax-navigator" / "log.md").read_text(encoding="utf-8")
        self.assertIn("2026-05-01", text)
        self.assertTrue(text.startswith("---\n"))

    def test_report_delivered_by_handback_is_read_from_the_transcript(self):
        transcript = Path(self.s.tmp.name) / "agent.jsonl"
        report = "Verdict...\n\n## Log\nacme-studio | free call | would book | lesson: name the takeaway\n"
        lines = [
            {"type": "assistant", "message": {"content": [{"type": "text", "text": "Reading files."}]}},
            {"type": "assistant", "message": {"content": [
                {"type": "tool_use", "name": "SubagentHandback", "input": {"message": report}}]}},
        ]
        transcript.write_text("\n".join(json.dumps(x) for x in lines) + "\n", encoding="utf-8")
        (self.s.agents / "client-voice").mkdir()
        self.s.run("memory_log.py", {"agent_type": "founder-os-memory:client-voice",
                                     "agent_transcript_path": str(transcript)})
        line = (self.s.agents / "client-voice" / "log.md").read_text(encoding="utf-8").splitlines()[-1]
        self.assertIn("| acme-studio | client-voice | acme-studio / free call / would book", line)

    def test_no_folder_no_config_no_message_means_no_write(self):
        self.s.run("memory_log.py", {"agent_type": "founder-os:strategist", "last_assistant_message": "x"})
        self.assertFalse((self.s.agents / "strategist").exists())
        self.s.run("memory_log.py", {"agent_type": "founder-os:cfo", "last_assistant_message": "x"}, config=False)
        self.s.run("memory_log.py", {"agent_type": "founder-os:cfo", "last_assistant_message": "  "})
        self.assertFalse((self.s.agents / "cfo" / "log.md").exists())


class GuardTest(unittest.TestCase):
    def setUp(self):
        self.s = Sandbox()

    def tearDown(self):
        self.s.close()

    def decision(self, agent, path, config=True):
        payload = {"tool_name": "Write", "tool_input": {"file_path": str(path)}}
        if agent:
            payload["agent_type"] = agent
        out = self.s.run("write_guard.py", payload, config=config)
        return out["hookSpecificOutput"]["permissionDecision"] if out else "pass"

    def test_companion_writes_only_to_inbox(self):
        agent = "founder-os-memory:legal-navigator"
        self.assertEqual(self.decision(agent, self.s.inbox / "note.md"), "pass")
        self.assertEqual(self.decision(agent, self.s.vault / "DEV" / "x.md"), "deny")
        self.assertEqual(self.decision(agent, self.s.inbox / ".." / "x.md"), "deny")
        self.assertEqual(self.decision(agent, self.s.inbox / "note.md", config=False), "deny")

    def test_no_subagent_writes_role_memory(self):
        target = self.s.agents / "cfo" / "memory.md"
        self.assertEqual(self.decision("general-purpose", target), "deny")
        self.assertEqual(self.decision(None, target), "pass")
        self.assertEqual(self.decision("general-purpose", self.s.vault / "DEV" / "x.md"), "pass")


class StructureTest(unittest.TestCase):
    def test_manifest_and_hooks_point_at_real_files(self):
        manifest = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["name"], "founder-os-memory")
        hooks = json.loads((HOOKS / "hooks.json").read_text(encoding="utf-8"))["hooks"]
        self.assertEqual(set(hooks), {"SubagentStart", "SubagentStop", "PreToolUse"})
        for groups in hooks.values():
            for group in groups:
                for hook in group["hooks"]:
                    script = hook["command"].split("/hooks/")[1].strip('"')
                    self.assertTrue((HOOKS / script).is_file(), script)

    def test_marketplace_lists_the_companion_without_a_second_version_site(self):
        market = json.loads((REPO_ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        entry = [p for p in market["plugins"] if p["name"] == "founder-os-memory"]
        self.assertEqual(len(entry), 1)
        self.assertEqual(entry[0]["source"], "./founder-os-memory")
        self.assertNotIn("version", entry[0])
        self.assertEqual(market["plugins"][0]["name"], "founder-os")

    def test_agents_hold_house_rule_zero(self):
        found = set()
        for path in sorted((PLUGIN / "agents").glob("*.md")):
            meta, body = frontmatter(path)
            found.add(meta["name"])
            self.assertEqual(meta["name"], path.stem)
            tools = {t.strip() for t in str(meta.get("tools", "")).split(",") if t.strip()}
            self.assertTrue(tools, path)
            self.assertFalse(tools & OUTBOUND, (path, tools & OUTBOUND))
            self.assertFalse(any(t.startswith("mcp__") for t in tools), path)
            for heading in ("## What triggers you", "## What you do",
                            "## What you produce", "## Who you hand off to"):
                self.assertIn(heading, body, (path, heading))
            self.assertIn("## Log", body, path)
        self.assertEqual(found, COMPANION_AGENTS)

    def test_skills_have_names_and_descriptions(self):
        names = set()
        for path in sorted((PLUGIN / "skills").glob("*/SKILL.md")):
            meta, _ = frontmatter(path)
            self.assertEqual(meta["name"], path.parent.name)
            self.assertTrue(meta.get("description"))
            names.add(meta["name"])
        self.assertEqual(names, {"memory-setup", "memory-curate", "facts-refresh"})

    def test_jurisdiction_packs_cite_only_https_sources(self):
        for path in sorted((PLUGIN / "packs").glob("*/sources.yaml")):
            pack = yaml.safe_load(path.read_text(encoding="utf-8"))
            self.assertTrue(pack["topics"], path)
            for topic in pack["topics"]:
                self.assertTrue(topic["sources"], topic["id"])
                for url in topic["sources"]:
                    self.assertTrue(url.startswith("https://"), url)

    def test_templates_exist_for_every_vault_file(self):
        for name in ("team.md", "profile.md", "knowledge.md", "memory.md", "log.md", "fact.md"):
            self.assertTrue((PLUGIN / "templates" / name).is_file(), name)


if __name__ == "__main__":
    unittest.main()
