"""Starter 3.9 entry: AGENTS.md is the client's constitution; CLAUDE.md is its one-line pointer.

Deterministic checks cover the shipped files, the route check and the pre-3.9 migration. What a
fresh host session actually loads needs its own session evidence and is not proven here.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

import harness

sys.path.insert(0, harness.AIOS_DIR)
from aioslib import adapters, release
from aioslib.util import Refusal

ROOT = harness.REPO_ROOT
SEED_LINES = ["@.aios/operator_core/OPERATOR_CORE.md", "@00_AIOS/routing.md", "@docs/output-routing.md"]


def read(rel, root=ROOT):
    with open(os.path.join(root, rel), encoding="utf-8") as fh:
        return fh.read()


def write(root, rel, text):
    with open(os.path.join(root, rel), "w", encoding="utf-8") as fh:
        fh.write(text)


class Shipped(unittest.TestCase):
    def test_claude_md_is_only_the_pointer(self):
        self.assertEqual(read("CLAUDE.md"), adapters.CLAUDE_POINTER)

    def test_agents_md_is_the_constitution_with_every_seed_line(self):
        text = read("AGENTS.md")
        lines = [l.strip() for l in text.splitlines()]
        for line in SEED_LINES:
            self.assertIn(line, lines)
        self.assertIn("How each tool loads this file", text)
        self.assertNotIn("Managed Starter bootstrap", text)

    def test_it_stays_inside_codex_default_instruction_budget(self):
        self.assertLess(len(read("AGENTS.md").encode("utf-8")), 32 * 1024)

    def test_both_ship_as_seeds_and_seed_lines_target_agents(self):
        spec = json.loads(read("release/package_spec.json"))
        self.assertEqual(release.classify(spec, "AGENTS.md"), "seed")
        self.assertEqual(release.classify(spec, "CLAUDE.md"), "seed")
        self.assertEqual({e["path"] for e in spec["seed_lines"]}, {"AGENTS.md"})
        self.assertIn("AGENTS.md", json.loads(read("release/adapters.json"))["tools"]["codex"]["files"])

    def test_the_tree_route_is_clean(self):
        self.assertIsNone(adapters.entry_problem(ROOT))


class Migration(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)
        self.constitution = "# Your AIOS\nMY OWN CONSTITUTION\n\n" + "\n".join(SEED_LINES[:2]) + "\n"
        write(self.tmp, "CLAUDE.md", self.constitution)
        write(self.tmp, "AGENTS.md", adapters.LEGACY_AGENTS_BOOTSTRAP)

    def test_a_pre_3_9_workspace_is_reported(self):
        self.assertIn("adopt-entry", adapters.entry_problem(self.tmp))

    def test_adopt_entry_moves_the_constitution_byte_for_byte(self):
        self.assertTrue(adapters.adopt_entry(self.tmp))
        agents = read("AGENTS.md", self.tmp)
        self.assertTrue(agents.startswith(self.constitution))
        self.assertIn("How each tool loads this file", agents)
        self.assertEqual(read("CLAUDE.md", self.tmp), adapters.CLAUDE_POINTER)
        self.assertIsNone(adapters.entry_problem(self.tmp))
        self.assertEqual(adapters.adopt_entry(self.tmp), [])

    def test_seed_lines_the_upgrade_appended_to_the_bootstrap_are_kept_once(self):
        write(self.tmp, "AGENTS.md", adapters.LEGACY_AGENTS_BOOTSTRAP + "\n" + "\n".join(SEED_LINES) + "\n")
        adapters.adopt_entry(self.tmp)
        lines = [l.strip() for l in read("AGENTS.md", self.tmp).splitlines()]
        for line in SEED_LINES:
            self.assertEqual(lines.count(line), 1, line)

    def test_an_edited_agents_md_refuses_and_writes_nothing(self):
        write(self.tmp, "AGENTS.md", adapters.LEGACY_AGENTS_BOOTSTRAP + "\nmy own codex rule\n")
        before = (read("AGENTS.md", self.tmp), read("CLAUDE.md", self.tmp))
        with self.assertRaises(Refusal):
            adapters.adopt_entry(self.tmp)
        self.assertEqual((read("AGENTS.md", self.tmp), read("CLAUDE.md", self.tmp)), before)

    def test_the_command_refuses_uncommitted_entry_files(self):
        subprocess.run(["git", "init", "-q", self.tmp], check=True)
        subprocess.run(["git", "-C", self.tmp, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.tmp, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "x"], check=True)
        with open(os.path.join(self.tmp, "CLAUDE.md"), "a") as fh:
            fh.write("uncommitted\n")
        cmd = [sys.executable, os.path.join(harness.AIOS_DIR, "aios.py"), "adapters", "adopt-entry", "--target", self.tmp]
        proc = subprocess.run(cmd, capture_output=True, text=True, env=dict(os.environ, AIOS_NO_RELEASE_NOTICE="1"))
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("uncommitted", proc.stdout + proc.stderr)
        subprocess.run(["git", "-C", self.tmp, "checkout", "-q", "--", "CLAUDE.md"], check=True)
        proc = subprocess.run(cmd, capture_output=True, text=True, env=dict(os.environ, AIOS_NO_RELEASE_NOTICE="1"))
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(read("CLAUDE.md", self.tmp), adapters.CLAUDE_POINTER)


class UpgradeFrom38(harness.Sandbox):
    """A 3.8-shaped release (managed bootstrap, seed line on CLAUDE.md) upgraded to the 3.9 shape."""
    IMPORT = SEED_LINES[0]

    def setUp(self):
        super(UpgradeFrom38, self).setUp()
        from aioslib import install
        self.install = install
        s1 = dict(harness.PACKAGE_SPEC, seed_lines=[{"path": "CLAUDE.md", "line": self.IMPORT}])
        r1 = harness.bump_source(self.source, {
            ".aios/operator_core/OPERATOR_CORE.md": "core\n", "CLAUDE.md": "# Your AIOS\n\n%s\n" % self.IMPORT,
            "AGENTS.md": adapters.LEGACY_AGENTS_BOOTSTRAP, "release/package_spec.json": json.dumps(s1)})
        install.install(self.target, harness.approve(harness.build_manifest(self.source, r1, "1.0.0")),
                        self.source, harness.config())
        self.client = "# Your AIOS\nMY RULE\n\n%s\n" % self.IMPORT
        write(self.target, "CLAUDE.md", self.client)
        s2 = dict(s1, seed=s1["seed"] + ["AGENTS.md"], seed_lines=[{"path": "AGENTS.md", "line": self.IMPORT}])
        r2 = harness.bump_source(self.source, {
            "CLAUDE.md": adapters.CLAUDE_POINTER, "AGENTS.md": "# Your AIOS\nnew\n\n%s\n" % self.IMPORT,
            "release/package_spec.json": json.dumps(s2)})
        self.v2 = harness.approve(harness.build_manifest(self.source, r2, "1.1.0"))

    def test_upgrade_keeps_both_files_and_adds_the_seed_line_to_agents_once(self):
        self.install.upgrade(self.target, self.v2, self.source)
        self.assertEqual(read("CLAUDE.md", self.target), self.client)
        agents = read("AGENTS.md", self.target)
        self.assertTrue(agents.startswith(adapters.LEGACY_AGENTS_BOOTSTRAP))
        self.assertEqual([l.strip() for l in agents.splitlines()].count(self.IMPORT), 1)
        self.assertEqual(self.install.verify(self.target, source_repo=self.source)[0], [])
        adapters.adopt_entry(self.target)
        self.assertTrue(read("AGENTS.md", self.target).startswith(self.client))
        self.assertEqual(read("CLAUDE.md", self.target), adapters.CLAUDE_POINTER)
        self.assertEqual(self.install.verify(self.target, source_repo=self.source)[0], [])

    def test_rollback_refuses_until_agents_md_is_moved_aside_then_restores_the_bootstrap(self):
        self.install.upgrade(self.target, self.v2, self.source)
        adapters.adopt_entry(self.target)
        mine = read("AGENTS.md", self.target)
        with self.assertRaises(Refusal):
            self.install.rollback(self.target)
        self.assertEqual(read("AGENTS.md", self.target), mine)
        # the documented route: put the constitution back in CLAUDE.md, move AGENTS.md aside, roll back
        write(self.target, "CLAUDE.md", self.client)
        os.rename(os.path.join(self.target, "AGENTS.md"), os.path.join(self.target, "AGENTS.md.3-9"))
        self.install.rollback(self.target)
        self.assertEqual(read("AGENTS.md", self.target), adapters.LEGACY_AGENTS_BOOTSTRAP)
        self.assertEqual(read("CLAUDE.md", self.target), self.client)


if __name__ == "__main__":
    unittest.main()
