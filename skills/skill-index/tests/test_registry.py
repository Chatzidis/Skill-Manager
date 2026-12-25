"""Exercise first-use registry creation in a disposable profile only."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
import runpy
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "create_registry.py"
ONE = dict(name="motion", category="Interface", scope="user", status="explicit-only",
           purpose="Design motion.", when="Only on direct request. Skip static layouts.")
TWO = dict(name="provider:notes", category="Writing", scope="plugin", status="disabled",
           purpose="Format notes.", when="After enabling the plugin.")


class FirstUse(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.profile = self.root / "profile"
        self.profile.mkdir(mode=0o700)
        self.registry = self.profile / "SKILL-REGISTRY.md"
        for name in ("AGENTS.md", "CLAUDE.md", "config.toml"):
            (self.profile / name).write_bytes(b"retain\r\n")
        self.before = self.snapshot()

    def snapshot(self):
        return {p.name: (p.read_bytes(), p.stat().st_mtime_ns)
                for p in self.profile.iterdir() if p != self.registry}

    def run_setup(self, records, profile=None):
        return subprocess.run([sys.executable, "-IB", SCRIPT, "--profile", profile or self.profile],
                              cwd=self.root, input=json.dumps(records), text=True, capture_output=True)

    def test_creates_only_personalized_registry(self):
        result = self.run_setup([TWO, ONE])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("verified", result.stdout)
        text = self.registry.read_text()
        self.assertIn("## Interface", text)
        self.assertIn("## Writing", text)
        self.assertIn("- `provider:notes`", text)
        self.assertIn("disabled", text)
        self.assertIn("explicit-only", text)
        self.assertIn(ONE["when"], text)
        self.assertNotIn("skill-scout", text)
        self.assertEqual(self.registry.stat().st_mode & 0o777, 0o600)
        self.assertEqual(self.snapshot(), self.before)

    def test_concurrent_creators_publish_one_complete_registry(self):
        with ThreadPoolExecutor(max_workers=2) as pool:
            outcomes = list(pool.map(self.run_setup, ([ONE], [TWO])))
        self.assertEqual(sum(r.returncode == 0 for r in outcomes), 1)
        winner, loser = (ONE, TWO) if outcomes[0].returncode == 0 else (TWO, ONE)
        content = self.registry.read_text()
        self.assertIn(winner["when"], content)
        self.assertNotIn(loser["name"], content)
        self.assertEqual(self.snapshot(), self.before)

    def test_hard_link_to_manual_instructions_is_preserved(self):
        original = self.profile / "AGENTS.md"
        os.link(original, self.registry)
        self.assertNotEqual(self.run_setup([ONE]).returncode, 0)
        self.assertTrue(self.registry.samefile(original))
        self.assertEqual(self.snapshot(), self.before)

    def test_failed_verification_preserves_concurrent_edit(self):
        publish = runpy.run_path(str(SCRIPT))["publish"]
        link = os.link

        def edit_after_link(*args, **kwargs):
            link(*args, **kwargs)
            self.registry.write_bytes(b"concurrent edit")

        with patch.object(os, "link", edit_after_link), self.assertRaises(ValueError):
            publish(self.profile, b"expected")
        self.assertEqual(self.registry.read_bytes(), b"concurrent edit")
        self.assertEqual(self.snapshot(), self.before)

    def test_rerun_cannot_replace_or_merge(self):
        self.assertEqual(self.run_setup([ONE]).returncode, 0)
        self.registry.write_text("# My own headings\n")
        before = self.registry.stat().st_mtime_ns
        self.assertNotEqual(self.run_setup([TWO]).returncode, 0)
        self.assertEqual(self.registry.read_text(), "# My own headings\n")
        self.assertEqual(self.registry.stat().st_mtime_ns, before)
        self.assertEqual(self.snapshot(), self.before)

    def test_no_instruction_files_created_in_blank_profile(self):
        blank = self.root / "blank"
        blank.mkdir(mode=0o700)
        self.assertEqual(self.run_setup([ONE], blank).returncode, 0)
        self.assertEqual([x.name for x in blank.iterdir()], ["SKILL-REGISTRY.md"])

    def test_link_to_instructions_and_dangling_link_blocked(self):
        for dest in ("AGENTS.md", "missing"):
            self.registry.symlink_to(dest)
            self.assertNotEqual(self.run_setup([ONE]).returncode, 0)
            self.assertTrue(self.registry.is_symlink())
            self.registry.unlink()
            self.assertEqual(self.snapshot(), self.before)

    def test_no_redirected_missing_or_writable_profile(self):
        link = self.root / "link"
        link.symlink_to(self.profile)
        for path in (link, self.root / "missing", Path("profile")):
            self.assertNotEqual(self.run_setup([ONE], path).returncode, 0)
        self.profile.chmod(0o777)
        self.assertNotEqual(self.run_setup([ONE]).returncode, 0)
        self.assertFalse(self.registry.exists())
        self.assertFalse((self.root / "missing").exists())

    def test_ambiguous_or_unreviewed_records_make_no_partial_file(self):
        for rows in ([], [ONE, ONE], [ONE, dict(ONE, name="MOTION")],
                     [dict(ONE, category="Injected\n## Section")],
                     [dict(ONE, name="../name")], [dict(ONE, scope="other")],
                     [dict(ONE, description="raw metadata")], [dict(ONE, when="")],
                     [ONE, dict(TWO, purpose="x\u202econtrol")], [dict(ONE, status="guess")]):
            with self.subTest(rows=rows):
                self.assertNotEqual(self.run_setup(rows).returncode, 0)
                self.assertFalse(self.registry.exists())
                self.assertEqual(self.snapshot(), self.before)


if __name__ == "__main__":
    unittest.main()
