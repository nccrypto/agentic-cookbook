from __future__ import annotations
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class RecipeContractTests(unittest.TestCase):
    def test_every_recipe_has_required_contract_fields(self):
        recipes = sorted(p for p in (ROOT / "cookbooks").iterdir() if p.is_dir())
        self.assertGreaterEqual(len(recipes), 4)
        for recipe_dir in recipes:
            with self.subTest(recipe=recipe_dir.name):
                recipe = json.loads((recipe_dir / "recipe.json").read_text())
                for key in ["name", "slug", "status", "one_command", "requires_network", "requires_api_key", "writes_external_state", "expected_output"]:
                    self.assertIn(key, recipe)
                self.assertEqual(recipe["slug"], recipe_dir.name)
                self.assertFalse(recipe["requires_api_key"])
                self.assertFalse(recipe["writes_external_state"])
                self.assertTrue((recipe_dir / "README.md").exists())
                self.assertTrue((recipe_dir / "expected" / "output.example.json").exists())
                self.assertTrue((recipe_dir / "src" / "run.py").exists())

if __name__ == "__main__":
    unittest.main()
