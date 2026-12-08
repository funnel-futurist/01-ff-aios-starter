"""Release tag target: a later change merged before the approval record can never enter the tag."""

import json

import harness
from harness import Sandbox
from aioslib import release as release_mod, util


class ReleaseTagTarget(Sandbox):
    def _record_after_later_change(self, later):
        """The 3.9.0 sequence: build at the pin, merge a later change, then merge the approval record."""
        man = harness.approve(harness.build_manifest(self.source, self.rev, "1.0.1", record=None))
        later_rev = harness.bump_source(self.source, later, "later change merged first")
        record_rev = harness.bump_source(self.source, {
            "releases/%s.json" % man["release_id"]: json.dumps(man, indent=2) + "\n",
            "releases/%s.BRIEF.md" % man["release_id"]: "# brief\n",
        }, "approval record merged second")
        return man, later_rev, record_rev

    def test_regression_later_package_change_merged_before_the_record(self):
        man, _, record_rev = self._record_after_later_change({"START_HERE.md": "unreleased\n"})
        rid = man["release_id"]

        # The old procedure (tag the record commit) is refused by the existing check.
        code, out, err = self.cli("release", "check-tag", record_rev, "--release-id", rid,
                                  "--repo", self.source)
        self.assertEqual(code, util.EXIT_PACKAGE, out + err)
        self.assertIn("differs from the pin at START_HERE.md", out)

        # The new step computes the pin plus the record only, and verifies it strictly.
        code, out, err = self.cli("release", "tag-target", "--release-id", rid,
                                  "--record-rev", record_rev, "--repo", self.source)
        self.assertEqual(code, util.EXIT_OK, out + err)
        target = [l.split()[1] for l in out.splitlines() if l.startswith("target:")][0]
        self.assertEqual(util.git(self.source, ["rev-parse", target + "^"]), self.rev)
        changed = util.git(self.source, ["diff", "--name-only", self.rev, target]).splitlines()
        self.assertEqual(sorted(changed), ["releases/%s.BRIEF.md" % rid, "releases/%s.json" % rid])
        self.assertEqual(util.git(self.source, ["show", target + ":START_HERE.md"]),
                         util.git(self.source, ["show", self.rev + ":START_HERE.md"]))
        code, out, err = self.cli("release", "check-tag", target, "--release-id", rid,
                                  "--strict", "--repo", self.source)
        self.assertEqual(code, util.EXIT_OK, out + err)

        # The same record always yields the same commit.
        again, problems = release_mod.tag_target(self.source, rid, record_rev)
        self.assertEqual((again, problems), (target, []))

    def test_strict_refuses_a_later_change_outside_the_package(self):
        # evidence/ is excluded from the package, so the plain check cannot see this drift.
        man, _, record_rev = self._record_after_later_change({"evidence/notes.md": "later\n"})
        rid = man["release_id"]
        code, out, err = self.cli("release", "check-tag", record_rev, "--release-id", rid,
                                  "--repo", self.source)
        self.assertEqual(code, util.EXIT_OK, out + err)
        code, out, err = self.cli("release", "check-tag", record_rev, "--release-id", rid,
                                  "--strict", "--repo", self.source)
        self.assertEqual(code, util.EXIT_PACKAGE, out + err)
        self.assertIn("strict: evidence/notes.md differs from the pinned commit", out)

    def test_a_draft_record_has_no_tag_target(self):
        man = harness.build_manifest(self.source, self.rev, "1.0.1", record="branch")
        code, out, err = self.cli("release", "tag-target", "--release-id", man["release_id"],
                                  "--repo", self.source)
        self.assertEqual(code, util.EXIT_PACKAGE, out + err)
        self.assertIn("no tag target; nothing was written", out)
        self.assertEqual(util.git(self.source, ["tag", "-l"]), "")
