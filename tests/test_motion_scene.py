"""Motion profile provenance/time boundaries through the actual scene CLI."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/motion-design-distill/scripts/profile_tools.py"


def profile(kind="linear"):
    return {"scene": "motion", "identity": {"name": "Synthetic motion fixture"},
            "context": {"delivery": kind},
            "sources": [{"id": "s", "kind": "test-fixture", "locator": "synthetic"}],
            "evidence": [{"id": "e", "source_id": "s", "location": "0-500ms",
                          "method": "recording", "status": "observed", "value": "Synthetic test data, not a real source review"}],
            "sequences": [{"id": "seq", "purpose": "Connect two poses", "delivery_kind": kind,
                           "trigger": "explicit local input", "duration_ms": 500,
                           "status": "observed", "evidence_ids": ["e"]}],
            "tracks": [{"id": "track", "sequence_id": "seq", "subject": "object-a",
                        "property": "translateX", "from": 0, "to": 100,
                        "start_ms": 0, "end_ms": 500, "status": "observed", "evidence_ids": ["e"]}],
            "cues": [{"id": "cue", "sequence_id": "seq", "kind": "caption",
                      "meaning": "Name the object", "at_ms": 200,
                      "status": "declared", "evidence_ids": ["e"]}]}


class MotionScene(unittest.TestCase):
    def validate_profile(self, value):
        with tempfile.TemporaryDirectory() as temporary:
            source = Path(temporary) / "profile.json"
            source.write_text(json.dumps(value))
            run = subprocess.run([sys.executable, "-B", str(SCRIPT), "validate", str(source)],
                                 capture_output=True, text=True)
            result = json.loads(run.stdout)
            return result, {x["code"] for x in result.get("issues", []) if x["level"] == "error"}

    def test_interactive_and_linear_profiles_preserve_their_scope(self):
        for kind in ["interactive", "linear"]:
            result, errors = self.validate_profile(profile(kind))
            self.assertFalse(errors, result)
            self.assertEqual(result["coverage"]["tracks"], 1)
            self.assertTrue(any(x["code"] == "transfer-unverified" for x in result["issues"]))

    def test_static_evidence_does_not_become_observed_motion(self):
        value = profile(); value["evidence"][0]["method"] = "screenshot"
        _, errors = self.validate_profile(value)
        self.assertIn("temporal-not-observed", errors)
        for key in ["sequences", "tracks"]:
            value[key][0]["status"] = "declared"
        _, errors = self.validate_profile(value)
        self.assertNotIn("temporal-not-observed", errors)

    def test_tracks_and_cues_require_a_real_sequence(self):
        value = profile()
        for key in ["tracks", "cues"]:
            changed = copy.deepcopy(value); changed[key][0]["sequence_id"] = "missing"
            _, errors = self.validate_profile(changed)
            self.assertIn("sequence-reference", errors)

    def test_invalid_times_and_partial_intervals_are_rejected(self):
        for start, end in [(-1, 200), (True, 200), (0, float("nan")), (300, 200), (0, None), (0, 501)]:
            with self.subTest(start=start, end=end):
                value = profile(); value["tracks"][0].update(start_ms=start, end_ms=end)
                _, errors = self.validate_profile(value)
                self.assertTrue(errors)
        value = profile(); value["cues"][0]["at_ms"] = 501
        _, errors = self.validate_profile(value)
        self.assertIn("sequence-bounds", errors)

    def test_zero_length_cut_and_unknown_interval_are_not_invented(self):
        value = profile(); value["tracks"][0].update(start_ms=100, end_ms=100)
        _, errors = self.validate_profile(value); self.assertFalse(errors)
        value["tracks"][0].update(start_ms=None, end_ms=None, status="unknown", **{"from": None, "to": None})
        _, errors = self.validate_profile(value); self.assertFalse(errors)

    def test_partial_reference_remains_valid_without_a_temporal_claim(self):
        value = profile(); value.pop("sequences"); value.pop("tracks"); value.pop("cues")
        result, errors = self.validate_profile(value)
        self.assertFalse(errors)
        self.assertTrue(any(x["code"] == "motion-partial" for x in result["issues"]))

    def test_empty_rule_content_is_rejected_and_unknown_is_explicit(self):
        value = profile()
        rule = {"id": "rule", "status": "declared", "evidence_ids": ["e"]}
        value["motion_rules"] = [rule]
        for content in [None, "", "   "]:
            rule["value"] = content
            _, errors = self.validate_profile(value)
            self.assertIn("text", errors)
        del rule["value"]
        _, errors = self.validate_profile(value); self.assertIn("text", errors)
        rule.update(status="unknown", value=None, evidence_ids=[])
        _, errors = self.validate_profile(value); self.assertFalse(errors)

    def test_observed_structured_timing_needs_temporal_evidence(self):
        value = profile()
        for key in ["sequences", "tracks", "cues"]:
            value.pop(key)
        value["motion_rules"] = [{"id": "rule", "status": "observed", "evidence_ids": ["e"],
                                  "value": "Travel between the declared poses", "duration_ms": 500}]
        value["evidence"][0]["method"] = "screenshot"
        _, errors = self.validate_profile(value); self.assertIn("temporal-not-observed", errors)
        value["evidence"][0]["method"] = "recording"
        _, errors = self.validate_profile(value); self.assertFalse(errors)
        value["evidence"][0].update(method="source-code", status="declared")
        value["motion_rules"][0]["status"] = "declared"
        _, errors = self.validate_profile(value); self.assertFalse(errors)

    def test_structured_timing_values_are_finite_nonnegative_numbers(self):
        value = profile()
        value["motion_rules"] = [{"id": "rule", "status": "declared", "evidence_ids": ["e"], "value": "Timing proposal"}]
        for field in ["duration_ms", "delay_ms", "stagger_ms"]:
            for time in [-1, True, float("inf"), float("nan"), "500"]:
                rule = value["motion_rules"][0]; rule[field] = time
                _, errors = self.validate_profile(value); self.assertIn("motion-time", errors)
                del rule[field]
        value["motion_rules"][0]["duration_ms"] = 0
        _, errors = self.validate_profile(value); self.assertFalse(errors)

    def test_prose_timing_warns_without_claiming_semantic_detection(self):
        value = profile()
        value["motion_rules"] = [{"id": "rule", "status": "declared", "evidence_ids": ["e"], "value": "持续 500ms"}]
        result, errors = self.validate_profile(value)
        self.assertFalse(errors)
        self.assertTrue(any(i["code"] == "unstructured-timing" for i in result["issues"]))

    def test_package_preserves_tracks_and_rejects_unrelated_catalog(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); source = root / "profile.json"; source.write_text(json.dumps(profile()))
            base = [sys.executable, "-B", str(SCRIPT), "package", str(source),
                    "--name", "motion-fixture", "--out", str(root / "out")]
            run = subprocess.run(base, capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            installed = root / "out/motion-fixture"
            self.assertIn('"object-a"', (installed / "references/patterns.md").read_text())
            self.assertTrue((installed / "references/records/motion-delivery.md").is_file())
            run = subprocess.run([sys.executable, "-B", str(installed / "scripts/motion_tools.py"), "doctor"],
                                 capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            # An unavailable optional engine runtime does not install anything.
            self.assertFalse((installed / "node_modules").exists())
            catalog = base.copy(); catalog[catalog.index("--name") + 1] = "motion-catalog"
            reject = subprocess.run(catalog + ["--with-catalog"], capture_output=True, text=True)
            self.assertNotEqual(reject.returncode, 0)
            self.assertIn("requires a UI/web branch", reject.stderr)
            self.assertFalse((root / "out/motion-catalog").exists())


if __name__ == "__main__":
    unittest.main()
