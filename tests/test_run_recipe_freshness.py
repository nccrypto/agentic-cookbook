from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class RunRecipeFreshnessTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        scripts = self.root / "scripts"
        scripts.mkdir()
        for name in ("run_recipe.py", "check_expected_outputs.py"):
            shutil.copyfile(ROOT / "scripts" / name, scripts / name)
        recipe = self.root / "cookbooks" / "fixture"
        (recipe / "src").mkdir(parents=True)
        (recipe / "expected").mkdir()
        (recipe / "recipe.json").write_text("{}")
        (recipe / "expected" / "output.example.json").write_text('{"value": 1}')
        self.child = recipe / "src" / "run.py"
        self.output = self.root / "outputs" / "fixture" / "actual.json"
        self.output.parent.mkdir(parents=True)
        self.old = b'{"value": 1}'
        self.output.write_bytes(self.old)

    def write_child(self, body):
        self.child.write_text(
            "import argparse\nfrom pathlib import Path\n"
            "parser = argparse.ArgumentParser()\n"
            "parser.add_argument('--output', required=True)\n"
            "output = Path(parser.parse_args().output)\n" + body + "\n"
        )

    def invoke(self, *args):
        return subprocess.run(
            [sys.executable, *args], cwd=self.root,
            capture_output=True, text=True,
        )

    def assert_clean_stage(self):
        self.assertEqual(list(self.output.parent.iterdir()), [self.output])

    def test_no_write_cannot_pass_runner_or_comparator(self):
        self.write_child("pass")
        for args in [("scripts/run_recipe.py", "fixture"),
                     ("scripts/check_expected_outputs.py",)]:
            with self.subTest(args=args):
                result = self.invoke(*args)
                self.assertNotEqual(result.returncode, 0)
                self.assertNotIn('"status": "ok"', result.stdout)
                self.assertNotIn("PASS fixture", result.stdout)
                self.assertEqual(self.output.read_bytes(), self.old)
                self.assert_clean_stage()

    def test_fresh_write_replaces_previous_output(self):
        self.write_child("output.write_text('{\"value\": 2}')")
        result = self.invoke("scripts/run_recipe.py", "fixture")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["output"], "outputs/fixture/actual.json")
        self.assertEqual(json.loads(self.output.read_text()), {"value": 2})
        self.assert_clean_stage()

    def test_partial_nonzero_write_does_not_replace_previous_output(self):
        self.write_child("output.write_text('partial')\nraise SystemExit(2)")
        result = self.invoke("scripts/run_recipe.py", "fixture")
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn('"status": "ok"', result.stdout)
        self.assertEqual(self.output.read_bytes(), self.old)
        self.assert_clean_stage()

    def test_no_previous_output_is_not_a_success(self):
        self.output.unlink()
        self.write_child("pass")
        result = self.invoke("scripts/run_recipe.py", "fixture")
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.output.exists())
        self.assertEqual(list(self.output.parent.iterdir()), [])

    def test_symlink_to_old_result_is_not_a_fresh_write(self):
        self.write_child("output.symlink_to(Path.cwd() / 'outputs/fixture/actual.json')")
        result = self.invoke("scripts/run_recipe.py", "fixture")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.output.read_bytes(), self.old)
        self.assert_clean_stage()


if __name__ == "__main__":
    unittest.main()
