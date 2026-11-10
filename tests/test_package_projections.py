"""Regenerate known references read-only; keep hand-authored and runtime files intact."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from test_integrity_gate import REPO, SCENES


def hashes(root):
    return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in root.rglob("*") if p.is_file()}


class PackageProjections(unittest.TestCase):
    def test_regeneration_check_detects_drift_without_rewriting_the_package(self):
        for scene in SCENES:
            with self.subTest(scene=scene), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary)
                profile = {"scene": scene, "identity": {"name": "Projection fixture"},
                    "sources": [{"id": "s", "kind": "brief", "locator": "synthetic fixture"}],
                    "evidence": [{"id": "e", "source_id": "s", "location": "fixture", "method": "brief",
                                  "status": "declared", "value": "Original brief, not a source study"}]}
                source = root / "profile.json"; source.write_text(json.dumps(profile))
                script = REPO / "skills" / (scene + "-design-distill") / "scripts/profile_tools.py"
                command = [sys.executable, "-B", str(script), "package", str(source),
                           "--name", "projection-fixture", "--out", str(root / "out")]
                run = subprocess.run(command, capture_output=True, text=True)
                self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
                package = root / "out/projection-fixture"
                before = hashes(package)
                run = subprocess.run(command + ["--check"], capture_output=True, text=True)
                self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
                self.assertTrue(json.loads(run.stdout)["generated_check"]["matches"])
                self.assertEqual(hashes(package), before)
                # A hand-authored explanation is outside the generated projection set.
                (package / "references/handwritten-guide.md").write_text("Keep this explanation")
                target = package / "references/patterns.md"
                target.write_text(target.read_text() + "\nManual drift\n")
                before = hashes(package)
                run = subprocess.run(command + ["--check"], capture_output=True, text=True)
                self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
                self.assertEqual(json.loads(run.stdout)["generated_check"]["drift"], ["references/patterns.md"])
                self.assertEqual(hashes(package), before)
                target.unlink()
                run = subprocess.run(command + ["--check"], capture_output=True, text=True)
                self.assertEqual(run.returncode, 1)
                self.assertFalse(target.exists())
                manifest = json.loads((package / "references/package-manifest.json").read_text())
                self.assertEqual(manifest["generator"]["sha256"], hashlib.sha256(script.read_bytes()).hexdigest())
                domain = script.parent / "domain.py"
                self.assertEqual(manifest["generator"]["domain_sha256"], hashlib.sha256(domain.read_bytes()).hexdigest())
                self.assertEqual(manifest["generator"]["version"], "2")

    def test_check_does_not_create_a_missing_package(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "profile.json"
            source.write_text(json.dumps({"scene": "ui", "identity": {"name": "Missing fixture"},
                "sources": [{"id": "s", "kind": "brief", "locator": "fixture"}],
                "evidence": [{"id": "e", "source_id": "s", "location": "fixture", "method": "brief",
                              "status": "declared", "value": "Fixture"}]}))
            run = subprocess.run([sys.executable, "-B", str(REPO / "skills/ui-design-distill/scripts/profile_tools.py"),
                "package", str(source), "--name", "missing", "--out", str(root / "out"), "--check"], capture_output=True, text=True)
            self.assertEqual(run.returncode, 1)
            self.assertFalse((root / "out").exists())


if __name__ == "__main__":
    unittest.main()
