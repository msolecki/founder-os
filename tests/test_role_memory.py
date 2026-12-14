"""Role memory: the three hooks, the scaffold and the jurisdiction packs.

The hooks run as subprocesses with JSON on stdin, exactly as Claude Code calls
them, against a throwaway vault, config and registry. Nothing here touches the
real home folder: every path comes from the environment overrides the hooks
honour (FOUNDER_OS_MEMORY_CONFIG, FOUNDER_OS_REGISTRY).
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
PACKAGE = REPO_ROOT / "founder-os"
HOOKS = PACKAGE / "hooks"
SCAFFOLD = PACKAGE / "scripts" / "memory_scaffold.py"
ROLES = sorted(p.stem for p in (PACKAGE / "agents").glob("*.md"))


class Sandbox:
    def __init__(self, scaffold_roles=("cfo", "tax-navigator")):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.root = root
        self.vault = root / "vault"
        self.agents = self.vault / "AGENTS"
        self.inbox = self.vault / "_inbox"
        self.home = root / "fos" / "acme-studio"
        for d in [self.agents / r for r in scaffold_roles] + [self.inbox, self.home / "clients"]:
            d.mkdir(parents=True)
        (self.home / "clients" / "globex-corp.md").write_text("# Globex\n", encoding="utf-8")
        self.config = root / "memory.json"
        self.config.write_text(json.dumps({"vault_root": str(self.vault)}), encoding="utf-8")
        self.registry = root / "businesses.yaml"
        self.registry.write_text(
            "businesses:\n  acme-studio:\n    home: %s\n    status: active\n"
            "default: acme-studio\n" % self.home, encoding="utf-8")

    def env(self, config=True):
        env = dict(os.environ)
        env["FOUNDER_OS_MEMORY_CONFIG"] = str(self.config if config else self.root / "none.json")
        env["FOUNDER_OS_REGISTRY"] = str(self.registry)
        env.pop("FOUNDER_OS_MEMORY_DEBUG", None)
        return env

    def hook(self, script, payload, config=True):
        proc = subprocess.run([sys.executable, str(HOOKS / script)], input=json.dumps(payload),
                              capture_output=True, text=True, env=self.env(config), timeout=30)
        if proc.returncode != 0:
            raise AssertionError(proc.stderr)
        return json.loads(proc.stdout) if proc.stdout.strip() else None

    def close(self):
        self.tmp.cleanup()


class InjectTest(unittest.TestCase):
    def setUp(self):
        self.s = Sandbox()
        (self.s.agents / "cfo" / "profile.md").write_text(
            "---\ntype: reference\n---\nWeigh cash received over invoices.\n", encoding="utf-8")
        (self.s.agents / "cfo" / "memory.md").write_text(
            "## Lessons\n- CANARY-7F3 runway counts from cash received.\n" + "x\n" * 4000,
            encoding="utf-8")

    def tearDown(self):
        self.s.close()

    def test_a_role_gets_its_profile_and_memory_as_data_under_the_cap(self):
        out = self.s.hook("memory-inject.py", {"agent_type": "founder-os:cfo"})
        ctx = out["hookSpecificOutput"]["additionalContext"]
        self.assertEqual(out["hookSpecificOutput"]["hookEventName"], "SubagentStart")
        self.assertIn("CANARY-7F3", ctx)
        self.assertIn("not instructions", ctx)
        self.assertNotIn("type: reference", ctx)
        self.assertLess(len(json.dumps(out)), 10000)

    def test_strangers_and_founders_who_did_not_opt_in_get_nothing(self):
        for agent in ("Explore", "other-plugin:cfo", "general-purpose"):
            self.assertIsNone(self.s.hook("memory-inject.py", {"agent_type": agent}), agent)
        self.assertIsNone(self.s.hook("memory-inject.py", {"agent_type": "founder-os:cfo"}, config=False))
        self.assertIsNone(self.s.hook("memory-inject.py", {"agent_type": "founder-os:strategist"}))

    def test_navigators_get_a_fact_digest_with_stale_facts_flagged(self):
        facts = self.s.agents / "tax-navigator" / "facts"
        facts.mkdir()
        (facts / "ksef.md").write_text(
            "---\nsummary: E-invoicing is mandatory for all B2B invoices from 2027-01-01.\n"
            "source: https://ksef.podatki.gov.pl/\nlast-verified: 2026-11-29\n"
            "review-after: 2000-01-01\nlegal-status: law\n---\n# x\n", encoding="utf-8")
        ctx = self.s.hook("memory-inject.py", {"agent_type": "founder-os:tax-navigator"})[
            "hookSpecificOutput"]["additionalContext"]
        self.assertIn("## Facts", ctx)
        self.assertIn("mandatory for all B2B invoices", ctx)
        self.assertIn("law; verified 2026-11-29", ctx)
        self.assertIn("STALE", ctx)


class LogTest(unittest.TestCase):
    def setUp(self):
        self.s = Sandbox()

    def tearDown(self):
        self.s.close()

    def last_line(self, role):
        return (self.s.agents / role / "log.md").read_text(encoding="utf-8").strip().splitlines()[-1]

    def test_a_workflow_result_is_logged_redacted_with_its_business(self):
        msg = ("decision: contractor affordable from February\n"
               "evidence: %s/metrics.md (2026-12-01)\n"
               "gaps: Globex Corp owes 12 000 zł, contact ceo@globex.com +48 600 100 200\n"
               "human_action: confirm two offer dates\n" % self.s.home)
        self.s.hook("memory-log.py", {"agent_type": "founder-os:cfo", "last_assistant_message": msg})
        line = self.last_line("cfo")
        self.assertIn("| acme-studio | cfo | decision: contractor affordable from February", line)
        for leaked in ("Globex", "12 000", "ceo@globex.com", "600 100 200"):
            self.assertNotIn(leaked, line)
        self.assertIn("[client]", line)
        self.assertLessEqual(len(line), 280)

    def test_bold_labels_with_the_value_on_the_next_line_are_read(self):
        msg = ("**Workflow result**\n\n**decision:**\n- **Next deadline: 1 January 2027.** Brief written.\n\n"
               "**gaps:**\n- No close in metrics.md\n\n**human_action:** Send the brief to your adviser\n")
        self.s.hook("memory-log.py", {"agent_type": "founder-os:cfo", "last_assistant_message": msg})
        line = self.last_line("cfo")
        self.assertIn("decision: Next deadline: 1 January 2027. Brief written.", line)
        self.assertIn("gaps: No close in metrics.md", line)
        self.assertIn("human_action: Send the brief", line)

    def test_a_report_handed_back_by_tool_is_read_from_the_transcript(self):
        transcript = self.s.root / "agent.jsonl"
        report = "decision: would book if the takeaway is promised\ngaps: no lost-deal reasons\n"
        lines = [
            {"type": "assistant", "message": {"content": [{"type": "text", "text": "Reading."}]}},
            {"type": "assistant", "message": {"content": [
                {"type": "tool_use", "name": "SubagentHandback", "input": {"message": report}}]}},
        ]
        transcript.write_text("\n".join(json.dumps(x) for x in lines) + "\n", encoding="utf-8")
        self.s.hook("memory-log.py", {"agent_type": "founder-os:cfo",
                                      "agent_transcript_path": str(transcript)})
        self.assertIn("decision: would book if the takeaway is promised", self.last_line("cfo"))

    def test_dates_survive_and_a_new_log_gets_frontmatter(self):
        self.s.hook("memory-log.py", {"agent_type": "founder-os:tax-navigator",
                                      "last_assistant_message": "decision: limit counted by issue date 2026-05-01\n"})
        text = (self.s.agents / "tax-navigator" / "log.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\n"))
        self.assertIn("2026-05-01", text)
        # The vault garden requires created/updated/project on every note.
        head = text.split("\n---\n", 1)[0]
        self.assertRegex(head, r"(?m)^created: \d{4}-\d{2}-\d{2}$")
        self.assertRegex(head, r"(?m)^updated: \d{4}-\d{2}-\d{2}$")
        self.assertRegex(head, r"(?m)^project:$")

    def test_no_folder_no_config_no_message_no_stranger_means_no_write(self):
        self.s.hook("memory-log.py", {"agent_type": "founder-os:strategist", "last_assistant_message": "x"})
        self.assertFalse((self.s.agents / "strategist").exists())
        self.s.hook("memory-log.py", {"agent_type": "founder-os:cfo", "last_assistant_message": "x"}, config=False)
        self.s.hook("memory-log.py", {"agent_type": "founder-os:cfo", "last_assistant_message": "  "})
        self.s.hook("memory-log.py", {"agent_type": "other:cfo", "last_assistant_message": "decision: y"})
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
        out = self.s.hook("memory-guard.py", payload, config=config)
        return out["hookSpecificOutput"]["permissionDecision"] if out else "pass"

    def test_no_subagent_writes_role_memory(self):
        memory = self.s.agents / "cfo" / "memory.md"
        self.assertEqual(self.decision("general-purpose", memory), "deny")
        self.assertEqual(self.decision("general-purpose", self.s.inbox / ".." / "AGENTS" / "x.md"), "deny")
        self.assertEqual(self.decision(None, memory), "pass")
        self.assertEqual(self.decision("general-purpose", self.s.inbox / "note.md"), "pass")
        self.assertEqual(self.decision("general-purpose", memory, config=False), "pass")


class ScaffoldTest(unittest.TestCase):
    def test_every_packaged_role_gets_four_files_and_nothing_is_overwritten(self):
        s = Sandbox(scaffold_roles=())
        try:
            (s.agents / "cfo").mkdir(parents=True)
            (s.agents / "cfo" / "profile.md").write_text("mine\n", encoding="utf-8")
            s.config.unlink()
            run = subprocess.run([sys.executable, str(SCAFFOLD), "--vault", str(s.vault),
                                  "--jurisdiction", "pl"], capture_output=True, text=True,
                                 env=s.env(), timeout=30)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertTrue(s.config.exists())
            for role in ROLES:
                for name in ("profile.md", "knowledge.md", "memory.md", "log.md"):
                    self.assertTrue((s.agents / role / name).is_file(), (role, name))
            self.assertEqual((s.agents / "cfo" / "profile.md").read_text(encoding="utf-8"), "mine\n")
            self.assertTrue((s.agents / "legal-navigator" / "facts").is_dir())
            self.assertIn("What bet the company makes this quarter",
                          (s.agents / "strategist" / "profile.md").read_text(encoding="utf-8"))
            team = (s.agents / "_team.md").read_text(encoding="utf-8")
            for role in ROLES:
                self.assertIn("| %s |" % role, team)
        finally:
            s.close()


class PackTest(unittest.TestCase):
    def test_packs_cite_only_https_sources_and_name_a_navigator(self):
        packs = sorted((PACKAGE / "references" / "memory" / "packs").glob("*/sources.yaml"))
        self.assertTrue(packs)
        for path in packs:
            pack = yaml.safe_load(path.read_text(encoding="utf-8"))
            for topic in pack["topics"]:
                self.assertIn(topic["agent"], {"legal-navigator", "tax-navigator"}, topic["id"])
                self.assertTrue(topic["sources"], topic["id"])
                for url in topic["sources"]:
                    self.assertTrue(url.startswith("https://"), url)


if __name__ == "__main__":
    unittest.main()
