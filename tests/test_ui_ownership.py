"""Keep interaction guidance searchable/portable without upgrading task evidence."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/ui-design-distill/scripts/profile_tools.py"


class InterfaceOwnership(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.profile = {"scene": "ui", "identity": {"name": "Ownership fixture"},
                        "sources": [{"id": "s", "kind": "fixture", "locator": "synthetic"}],
                        "evidence": [{"id": "e", "source_id": "s", "location": "fixture",
                                      "method": "inspection", "status": "declared", "value": "Declared synthetic contract"}],
                        "interaction_rules": [{"id": "stable-owner", "status": "declared",
                                               "evidence_ids": ["e"], "value": "Keep stable ownership across Undo"}]}

    def run_profile(self, operation, *args):
        source = self.root / "profile.json"; source.write_text(json.dumps(self.profile))
        return subprocess.run([sys.executable, "-B", str(SCRIPT), operation, str(source), *args],
                              capture_output=True, text=True)

    def test_interaction_guidance_survives_packaging_and_retrieval(self):
        run = self.run_profile("package", "--name", "ownership-fixture", "--out", str(self.root / "out"))
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        skill = self.root / "out/ownership-fixture"
        self.assertEqual(json.loads((skill / "references/profile.json").read_text())["interaction_rules"],
                         self.profile["interaction_rules"])
        query = subprocess.run([sys.executable, "-B", str(skill / "scripts/kit.py"), "search", "stable ownership"],
                               capture_output=True, text=True)
        self.assertEqual(query.returncode, 0, query.stdout + query.stderr)
        learned = json.loads(query.stdout)["learned"]
        self.assertTrue(any(x["collection"] == "interaction_rules" and x["record"]["id"] == "stable-owner" for x in learned))

    def test_guidance_does_not_establish_observed_task_paths(self):
        run = self.run_profile("validate")
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        result = json.loads(run.stdout)
        self.assertEqual(result["coverage"]["observed_edges"], 0)
        self.assertEqual(result["release_state"], "draft")
        self.assertTrue(any(x["code"] == "transfer-unverified" for x in result["issues"]))

    def test_interaction_status_cannot_upgrade_declared_evidence(self):
        self.profile["interaction_rules"][0]["status"] = "observed"
        run = self.run_profile("validate")
        self.assertNotEqual(run.returncode, 0)
        self.assertTrue(any(x["code"] == "status-upgrade" for x in json.loads(run.stdout)["issues"]))

    def test_empty_interaction_content_is_rejected(self):
        for value in [None, "", "   "]:
            self.profile["interaction_rules"][0]["value"] = value
            run = self.run_profile("validate")
            self.assertNotEqual(run.returncode, 0, run.stdout)
        del self.profile["interaction_rules"][0]["value"]
        self.assertNotEqual(self.run_profile("validate").returncode, 0)

    def test_ui_intent_timer_does_not_inherit_motion_evidence_requirements(self):
        self.profile["evidence"][0].update(status="observed", method="inspection")
        self.profile["interaction_rules"][0].update(status="observed", duration_ms=300,
                                                   value="Keep menu intent for the recorded guard interval")
        run = self.run_profile("validate")
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)

    def test_unknown_rule_content_can_remain_explicitly_unknown(self):
        self.profile["interaction_rules"][0].update(status="unknown", value=None, evidence_ids=[])
        run = self.run_profile("validate")
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)


if __name__ == "__main__":
    unittest.main()
