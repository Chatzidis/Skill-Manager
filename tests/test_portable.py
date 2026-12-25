"""Fresh-profile checks for the optional Skill Index helper. No external commands."""
import importlib.util
import tempfile
import unittest
from pathlib import Path

script = Path(__file__).resolve().parents[1] / "skills/skill-index/scripts/index.py"
spec = importlib.util.spec_from_file_location("index", script)
idx = importlib.util.module_from_spec(spec)
spec.loader.exec_module(idx)


class Portability(unittest.TestCase):
    def test_public_and_standalone_templates_match(self):
        root = Path(__file__).resolve().parents[1]
        template = Path("templates/SKILL-REGISTRY.md")
        self.assertEqual((root / template).read_bytes(),
                         (root / "skills/skill-index" / template).read_bytes())

    def test_inventory_before_first_registry(self):
        with tempfile.TemporaryDirectory() as d:
            registry = Path(d).resolve() / "SKILL-REGISTRY.md"
            try:
                content = idx.inventory_registry(registry)
            except FileNotFoundError:
                self.fail("First-time inventory requires an existing registry")
            self.assertEqual(content, "")
            self.assertFalse(registry.exists())

    def test_dangling_symlink_is_not_a_fresh_registry(self):
        with tempfile.TemporaryDirectory() as d:
            registry = Path(d).resolve() / "SKILL-REGISTRY.md"
            registry.symlink_to(registry.parent / "missing")
            with self.assertRaises((ValueError, OSError)):
                idx.inventory_registry(registry)

    def test_no_implicit_binary_on_another_machine(self):
        with self.assertRaises(ValueError):
            idx.inventory([], None)


if __name__ == "__main__":
    unittest.main()
