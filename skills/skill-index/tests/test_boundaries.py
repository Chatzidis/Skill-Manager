"""Offline checks for destination confinement and plain registry entries."""
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
INDEX = runpy.run_path(str(SCRIPTS / "index.py"))
WRITER = SCRIPTS / "create_registry.py"
GUARD = SCRIPTS / "check_target.py"
ROW = dict(name="motion", category="Interface", scope="user", status="enabled",
           purpose="Design motion.", when="For animated controls.")


class Boundaries(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.profile = Path(tmp.name).resolve()
        self.root = self.profile / "skills"
        self.root.mkdir(mode=0o700)
        self.skill = self.root / "motion"
        self.skill.mkdir(mode=0o700)
        self.entry = self.skill / "SKILL.md"
        self.entry.write_text("---\nname: motion\n---\n")
        self.registry = self.profile / "SKILL-REGISTRY.md"

    def check(self, name="motion", state="present", root=None, expect=None):
        args = [sys.executable, "-IB", GUARD, "--root", root or self.root,
                "--name", name, "--state", state]
        if expect is not None:
            args.extend(["--expect", expect])
        proc = subprocess.run(args, cwd=self.profile, capture_output=True, text=True, timeout=5)
        self.assertIn(proc.returncode, (0, 1), proc.stderr)
        return proc

    def test_present_and_absent_checks_write_nothing(self):
        good = self.check()
        self.assertEqual(good.returncode, 0, good.stderr)
        self.assertRegex(good.stdout.strip(), r"^[a-f0-9]{64}$")
        self.assertEqual(self.check(expect=good.stdout.strip()).returncode, 0)
        self.assertEqual(self.check("new", "absent").returncode, 0)
        self.assertEqual(self.check("new").returncode, 1)
        self.assertEqual(self.check(state="absent").returncode, 1)
        self.assertEqual(list(self.root.iterdir()), [self.skill])

    def test_changed_nested_file_invalidates_review(self):
        folder = self.skill / "references"
        folder.mkdir(mode=0o700)
        guide = folder / "guide.md"
        guide.write_text("before")
        approved = self.check().stdout.strip()
        guide.write_text("after!")
        self.assertEqual(self.check(expect=approved).returncode, 1)
        self.assertEqual(guide.read_text(), "after!")

    def test_rejects_unscoped_targets(self):
        for name in (".", "..", ".system", "../other", "x/y", "x\\y", "x\n", "a:b"):
            with self.subTest(name=name):
                self.assertEqual(self.check(name, "absent").returncode, 1)
        self.assertEqual(self.check("new", "absent", self.profile).returncode, 1)
        self.assertEqual(self.check("new", "absent", "skills").returncode, 1)

    def test_rejects_links_and_special_files(self):
        outside = self.profile / "AGENTS.md"
        outside.write_text("preserve")
        link = self.skill / "ref"
        link.symlink_to(outside)
        self.assertEqual(self.check().returncode, 1)
        link.unlink()
        os.link(outside, link)
        self.assertEqual(self.check().returncode, 1)
        link.unlink()
        os.mkfifo(link)
        self.assertEqual(self.check().returncode, 1)
        self.assertEqual(outside.read_text(), "preserve")

    def test_ancestor_and_dangling_links_are_not_empty_slots(self):
        alias = self.profile / "redirect"
        alias.symlink_to(self.profile)
        self.assertEqual(self.check("new", "absent", alias / "skills").returncode, 1)
        (self.root / "new").symlink_to(self.profile / "missing")
        self.assertEqual(self.check("new", "absent").returncode, 1)

    def test_rejects_shared_targets_and_non_skills(self):
        self.entry.unlink()
        self.assertEqual(self.check().returncode, 1)
        self.entry.write_text("existing")
        self.skill.chmod(0o777)
        self.assertEqual(self.check().returncode, 1)
        self.root.chmod(0o777)
        self.assertEqual(self.check("new", "absent").returncode, 1)

    def test_registry_in_untrusted_directory_is_not_read(self):
        self.registry.write_text("# Registry")
        self.profile.chmod(0o777)
        with self.assertRaises((ValueError, OSError)):
            INDEX["read_registry"](self.registry)

    def test_disappearance_after_open_is_not_first_setup(self):
        self.registry.write_text("# Registry")
        original = Path.lstat

        def remove_before_verify(path):
            if path == self.registry:
                path.unlink()
            return original(path)

        with patch.object(Path, "lstat", remove_before_verify), self.assertRaises(ValueError):
            INDEX["inventory_registry"](self.registry)

    def test_changed_directory_identity_invalidates_snapshot(self):
        digest = self.check().stdout.strip()
        old = self.root / "backup"
        self.skill.rename(old)
        self.skill.mkdir(mode=0o700)
        self.entry.write_bytes((old / "SKILL.md").read_bytes())
        self.entry.chmod((old / "SKILL.md").stat().st_mode & 0o777)
        self.assertEqual(self.check(expect=digest).returncode, 1)

    def test_active_markup_cannot_enter_registry_or_preview(self):
        for text in ("![badge](https://example.invalid/x)", "<img src=x>", "[click](file:///x)"):
            with self.subTest(text=text):
                self.reject_entries(json.dumps([dict(ROW, purpose=text)]))
                with self.assertRaises(ValueError):
                    INDEX["plan"]("## Tools\n", "Tools", "motion", text)

    def reject_entries(self, payload):
        proc = subprocess.run([sys.executable, "-IB", WRITER, "--profile", self.profile],
                              input=payload, text=True, capture_output=True)
        self.assertEqual(proc.returncode, 1, proc.stderr)
        self.assertFalse(self.registry.exists())

    def test_duplicate_json_keys_do_not_override_status(self):
        self.reject_entries('[{"status":"disabled",' + json.dumps(ROW)[1:] + "]")

    def test_template_hardlink_cannot_be_imported(self):
        mod = runpy.run_path(str(WRITER))
        source = self.profile / "unrelated"
        source.write_text("private\n<!-- skill-index:entries -->")
        template = self.profile / "template.md"
        os.link(source, template)
        mod["render"].__globals__["TEMPLATE"] = template
        with self.assertRaises((ValueError, OSError)):
            mod["render"]([ROW])


if __name__ == "__main__":
    unittest.main()
