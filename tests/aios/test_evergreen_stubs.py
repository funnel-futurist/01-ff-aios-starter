"""Starter 3.10: thin native skill stubs rendered from 00_AIOS/evergreen.json `skills[]`."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

import harness

sys.path.insert(0, harness.AIOS_DIR)
from aioslib import adapters
from aioslib.util import Refusal

PIN = "85ef042c" + "0" * 32
SEL = {"repository": "funnel-futurist/ff-evergreen-intelligence", "read_ref": PIN, "skills": [
    {"name": "utm_builder", "description": "Build tagged campaign links.",
     "path": "05_attention/methods/utm_builder/SKILL.md", "binding": "00_AIOS/bindings/utm_builder.md"}]}


class Stubs(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)
        self.put(SEL)
        harness.write(self.tmp, "00_AIOS/bindings/utm_builder.md", "inputs and destination\n")

    def put(self, sel):
        harness.write(self.tmp, adapters.EVERGREEN_PATH, json.dumps(sel))

    def read(self, rel):
        with open(os.path.join(self.tmp, rel), encoding="utf-8") as fh:
            return fh.read()

    def test_one_minimal_stub_per_host(self):
        written, removed = adapters.write_evergreen_stubs(self.tmp)
        self.assertEqual(sorted(written), [".agents/skills/utm_builder/SKILL.md", ".claude/skills/utm_builder/SKILL.md"])
        text = self.read(".claude/skills/utm_builder/SKILL.md")
        self.assertEqual(text, self.read(".agents/skills/utm_builder/SKILL.md"))
        for part in ("name: utm_builder", "05_attention/methods/utm_builder/SKILL.md", PIN, "00_AIOS/bindings/utm_builder.md"):
            self.assertIn(part, text)
        self.assertLess(len(text.splitlines()), 10)
        self.assertEqual(adapters.evergreen_stub_problems(self.tmp), [])
        self.assertEqual(adapters.write_evergreen_stubs(self.tmp), ([], []))

    def test_a_skill_without_company_specifics_needs_no_binding_file(self):
        for sel in (dict(SEL, skills=[{k: v for k, v in SEL["skills"][0].items() if k != "binding"}]),
                    dict(SEL, skills=[dict(SEL["skills"][0], binding=None)])):
            self.put(sel)
            adapters.write_evergreen_stubs(self.tmp)
            text = self.read(".claude/skills/utm_builder/SKILL.md")
            self.assertIn("00_AIOS/routing.md", text)
            self.assertNotIn("00_AIOS/bindings/", text)
            self.assertEqual(adapters.evergreen_stub_problems(self.tmp), [])

    def test_drift_and_deselection_are_reported_then_repaired(self):
        adapters.write_evergreen_stubs(self.tmp)
        with open(os.path.join(self.tmp, ".claude/skills/utm_builder/SKILL.md"), "a") as fh:
            fh.write("hand edit\n")
        self.assertTrue(adapters.evergreen_stub_problems(self.tmp))
        self.put(dict(SEL, skills=[]))
        self.assertEqual(len(adapters.evergreen_stub_problems(self.tmp)), 2)
        _, removed = adapters.write_evergreen_stubs(self.tmp)
        self.assertEqual(len(removed), 2)
        self.assertFalse(os.path.exists(os.path.join(self.tmp, ".claude/skills/utm_builder")))

    def test_an_existing_hand_written_skill_is_never_overwritten(self):
        harness.write(self.tmp, ".claude/skills/utm_builder/SKILL.md", "# my own skill\n")
        with self.assertRaises(Refusal):
            adapters.write_evergreen_stubs(self.tmp)
        self.assertEqual(self.read(".claude/skills/utm_builder/SKILL.md"), "# my own skill\n")
        self.assertFalse(os.path.exists(os.path.join(self.tmp, ".agents/skills/utm_builder/SKILL.md")))

    def test_a_skill_that_only_quotes_the_marker_is_not_treated_as_generated(self):
        own = "---\nname: utm_builder\n---\n\n# my own skill\n\nIt mentions %s in its notes.\n" % adapters.EVERGREEN_STUB_MARK
        harness.write(self.tmp, ".claude/skills/utm_builder/SKILL.md", own)
        with self.assertRaises(Refusal):
            adapters.write_evergreen_stubs(self.tmp)
        self.assertEqual(self.read(".claude/skills/utm_builder/SKILL.md"), own)

    def test_a_moving_ref_a_missing_binding_and_a_path_escape_refuse(self):
        for bad in (dict(SEL, read_ref="main"),
                    dict(SEL, skills=[dict(SEL["skills"][0], binding="00_AIOS/bindings/none.md")]),
                    dict(SEL, skills=[dict(SEL["skills"][0], path="../secrets.md")]),
                    dict(SEL, skills=[dict(SEL["skills"][0], name="../x")])):
            self.put(bad)
            with self.assertRaises(Refusal):
                adapters.render_evergreen_stubs(self.tmp)

    def test_no_selection_renders_nothing(self):
        self.put({"repository": None, "read_ref": "main", "brains": []})
        self.assertEqual(adapters.render_evergreen_stubs(self.tmp), {})

    def test_the_shipped_seed_selects_nothing(self):
        self.assertEqual(adapters.render_evergreen_stubs(harness.REPO_ROOT), {})

    def test_the_command_checks_and_writes(self):
        cmd = [sys.executable, os.path.join(harness.AIOS_DIR, "aios.py"), "adapters", "render-evergreen-skills", "--target", self.tmp]
        env = dict(os.environ, AIOS_NO_RELEASE_NOTICE="1")
        self.assertNotEqual(subprocess.run(cmd + ["--check"], capture_output=True, env=env).returncode, 0)
        self.assertEqual(subprocess.run(cmd, capture_output=True, env=env).returncode, 0)
        self.assertEqual(subprocess.run(cmd + ["--check"], capture_output=True, env=env).returncode, 0)


if __name__ == "__main__":
    unittest.main()
