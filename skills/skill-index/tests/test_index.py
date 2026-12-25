"""Small, offline checks for the local inventory and registry planner."""
import importlib.util
from pathlib import Path
import tempfile
import unittest

script = Path(__file__).resolve().parents[1] / "scripts" / "index.py"
spec = importlib.util.spec_from_file_location("local_skill_index", script)
idx = importlib.util.module_from_spec(spec)
spec.loader.exec_module(idx)

REGISTRY = """# Skills

## Web
- `animate` builds web motion. Pair with `choreograph`.
- Select `review` for review only.

## Tools
- `addon:item` is optional.
"""

def row(name, path=None, enabled=True, description=""):
    return dict(name=name, path=path or "/" + name + "/SKILL.md",
                enabled=enabled, scope="user", description=description)

class Checks(unittest.TestCase):
    def test_reference_is_not_a_registration(self):
        result = idx.report([row("animate"), row("review"), row("choreograph")], REGISTRY)
        self.assertEqual(result["unindexed"], ["choreograph"])
        self.assertEqual(result["not_seen"], ["addon:item"])

    def test_disabled_entries_are_retained(self):
        out = idx.report([row("review", enabled=False)], REGISTRY)
        self.assertEqual(out["disabled"], ["review"])
        self.assertNotIn("review", out["not_seen"])

    def test_avoid_duplicate_across_workspaces(self):
        out = idx.report([row("x"), row("x")], "")
        self.assertEqual(out["collisions"], {})
        self.assertEqual(out["unindexed"], ["x"])

    def test_same_name_in_two_places(self):
        out = idx.report([row("x"), row("X", "/project/X/SKILL.md")], "")
        self.assertEqual(sorted(out["collisions"].get("x",[])), ["/project/X/SKILL.md", "/x/SKILL.md"])

    def test_duplicate_registry(self):
        out = idx.report([], REGISTRY + "- `review` again.\n")
        self.assertEqual(out["duplicate_entries"], ["review"])

    def test_compare_covers_multiple_and_disabled(self):
        rows = [row("new",enabled=False), row("animate",description="CSS animation gesture transitions"),
                row("choreograph",description="coordinate animation across elements"),
                row("billing", description="payment reports")]
        result = idx.report(rows, REGISTRY, "NEW", "CSS animation gesture timing")
        self.assertEqual(result["name_matches"], ["new"])
        self.assertEqual(result["related"][:2], ["animate", "choreograph"])
        self.assertNotIn("billing", result["related"])

    def test_registry_terms_are_considered(self):
        self.assertEqual(idx.report([row("animate")], REGISTRY, "a", "motion")["related"], ["animate"])

    def test_untrusted_or_missing_registry(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp).resolve()/"index"
            with self.assertRaises((ValueError, OSError)):
                idx.read_registry(p)
            p.write_text(REGISTRY)
            link = Path(tmp).resolve()/"link"
            link.symlink_to(p)
            with self.assertRaises((ValueError, OSError)):
                idx.read_registry(link)
            self.assertEqual(idx.read_registry(p), REGISTRY)

    def test_partial_runtime_reply_must_not_look_empty(self):
        with self.assertRaises(ValueError):
            idx.check_groups([dict(cwd="/a",skills=[],errors=[])], ["/a","/b"])
        with self.assertRaises(ValueError):
            idx.check_groups([dict(cwd="/a",skills=[],errors=["error"])], ["/a"])

    def test_keep_project_and_plugin_identity(self):
        plugin = dict(row("a:item"),pluginId="a@local")
        repo = dict(row("r"),scope="repo")
        valid = idx.check_groups([dict(cwd="/a",skills=[plugin,repo],errors=[])], ["/a"])
        self.assertEqual(len(valid["/a"]),2)
        self.assertEqual(valid["/a"][0]["pluginId"],"a@local")
        self.assertEqual(valid["/a"][1]["scope"],"repo")

    def test_registry_plan_preserves_manual_text(self):
        delta = idx.plan(REGISTRY, "Web", "cards", "Guides accessible web cards.")
        self.assertIn("+- `cards` Guides accessible web cards.",delta)
        self.assertFalse(any(x.startswith("-- ") for x in delta.splitlines()))
        self.assertIn("## Web",delta)

    def test_registry_plan_refuses_unsafe_or_ambiguous_input(self):
        for section, name, text in [("Web","animate","again"),("Other","x","missing category"),
                                   ("Tools","x","one\n## Other"),("Web","../x","bad"),
                                   ("Web","x",""),("Web","x","hidden\u202econtrol")]:
            with self.subTest(section=section,name=name,text=text), self.assertRaises(ValueError):
                idx.plan(REGISTRY,section,name,text)
        with self.assertRaises(ValueError):
            idx.plan(REGISTRY+"\n## Web\n", "Web","x","ambiguous")

if __name__ == "__main__":
    unittest.main()
