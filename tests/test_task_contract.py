"""Task/knowledge scopes and delivery-specific gates through the actual CLI.

All captures and observations below are synthetic protocol fixtures, not reviews.
"""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from test_integrity_gate import build, bind_fixture, load, REPO, CONTEXTS, SCENES


def whole_fixture(tools, root, kind="original", capabilities=()):
    journal, profile = build(tools, root)
    spec = tools.checklist()
    loops = {"original": ["design"], "replica": ["distillation", "design"],
             "distill": ["distillation", "design", "feedback"]}[kind]
    scope = journal["review_scope"]
    scope.update(claim="whole_deliverable", task_kind=kind, capabilities=list(capabilities))
    scope["dimensions"] = {}
    for loop in loops:
        required = [c["id"] for c in spec[loop] if c["required"]]
        if loop == "design" and spec["scene"] == "motion":
            required += [c for c in ["interaction", "audiovisual"]
                         if (c == "interaction" and "interactive" in capabilities)
                         or (c == "audiovisual" and "audiovisual" in capabilities)]
        scope["dimensions"][loop] = required
        checks = journal["rounds"][0]["checks"] if loop == "design" else []
        for item in spec[loop]:
            dim = item["id"]
            if loop == "design" and dim == "integrity":
                continue
            passed = dim in required
            checks.append({"dimension": dim, "status": "passed" if passed else "not_applicable",
                           "notes": "Synthetic protocol fixture", "evidence_ids": ["e-" + c for c in CONTEXTS]})
            if not passed:
                continue
            for context in CONTEXTS:
                levels = ["detail"] if loop == "design" else ["whole", "detail", "relation"]
                for level in levels:
                    pid = "probe-" + loop + "-" + dim + "-" + context + "-" + level
                    journal["review_plan"].append({"id": pid, "loop": loop, "dimension": dim,
                        "subjects": ["field", "title"], "context": context, "method": "visual",
                        "level": level, "criterion": "Synthetic protocol fixture"})
                    e = next(e for e in journal["evidence"] if e["context"] == context)
                    e["coverage_ids"].append(pid)
                    e["observations"][pid] = "Synthetic observation only"
        if loop != "design":
            journal["rounds"].append({"id": "round-" + loop, "loop": loop, "checks": checks})
    for benchmark in journal["benchmarks"]:
        benchmark.update(criterion="Synthetic fixture criterion", references=["fixture"])
    if "feedback" in loops:
        journal["transfer_task"] = {"id": "new-fixture", "is_new": True, "input": "Different fixture brief",
            "artifact": "out.jpg", "differs_from_source": "Different content", "evaluator": "author", "source_access": []}
    if spec["scene"] == "web":
        scope["viewport_widths"] = {"wide": 800, "phone": 801}
    bind_fixture(journal, tools)
    journal["exit_assessment"]["review_sha256"] = tools.review_fingerprint(journal)
    return journal, profile


class TaskContract(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def validate(self, tools, journal, profile):
        journal["exit_assessment"]["review_sha256"] = tools.review_fingerprint(journal)
        return tools.validate(journal, tools.checklist(), profile, self.root)

    def test_whole_distillation_cannot_omit_unlisted_loops(self):
        for scene in SCENES:
            with self.subTest(scene=scene):
                tools = load(scene)
                journal, profile = whole_fixture(tools, self.root)
                journal["review_scope"]["task_kind"] = "distill"
                result = self.validate(tools, journal, profile)
                self.assertFalse(result["valid"])
                self.assertTrue(any("omitted required loops" in e for e in result["errors"]))
                self.assertNotEqual(result["loop_exit"]["state"], "PASS")

    def test_local_distillation_finish_is_not_whole_knowledge_acceptance(self):
        tools = load("ui")
        journal, profile = build(tools, self.root)
        journal["review_scope"]["task_kind"] = "distill"
        result = self.validate(tools, journal, profile)
        self.assertEqual(result["loop_exit"]["state"], "PASS", result)
        self.assertEqual(result["loop_exit"]["scope"], "local")
        self.assertEqual(result["loop_exit"]["task_kind"], "distill")
        self.assertEqual(result["release_state"], "draft")
        jp, pp = self.root / "review.json", self.root / "profile.json"
        jp.write_text(json.dumps(journal)); pp.write_text(json.dumps(profile))
        run = subprocess.run([sys.executable, "-B", str(REPO / "skills/ui-design-distill/scripts/loop_tools.py"),
            "finish", str(jp), "--profile", str(pp), "--artifact-root", str(self.root)], capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        output = json.loads(run.stdout)
        self.assertEqual((output["loop_exit"]["scope"], output["loop_exit"]["task_kind"], output["release_state"]),
                         ("local", "distill", "draft"))

    def test_original_profile_and_design_can_finish_without_claiming_knowledge_acceptance(self):
        for scene in SCENES:
            with self.subTest(scene=scene):
                tools = load(scene)
                journal, profile = whole_fixture(tools, self.root)
                # Updating a task-local brief is allowed when the binding is updated.
                profile.update(context={"purpose": "Updated original brief"})
                journal["profile_sha256"] = tools.fingerprint(profile)
                result = self.validate(tools, journal, profile)
                self.assertTrue(result["valid"], result["errors"])
                self.assertEqual(result["loop_exit"]["state"], "PASS", result["loop_exit"])
                self.assertEqual(result["release_state"], "draft")
                self.assertEqual(result["stop"], "accepted_for_recorded_scope")
                self.assertEqual(result["loops"]["feedback"], "not_run")
                jp, pp = self.root / "review.json", self.root / "profile.json"
                jp.write_text(json.dumps(journal)); pp.write_text(json.dumps(profile))
                run = subprocess.run([sys.executable, "-B", str(REPO / "skills" / (scene + "-design-distill") / "scripts/loop_tools.py"),
                    "finish", str(jp), "--profile", str(pp), "--artifact-root", str(self.root)], capture_output=True, text=True)
                self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
                self.assertIn("three_loop_knowledge", json.loads(run.stdout)["status_objects"]["release_state"])

    def test_replica_requires_source_review_but_no_transfer(self):
        tools = load("ui")
        journal, profile = whole_fixture(tools, self.root, "replica")
        result = self.validate(tools, journal, profile)
        self.assertEqual(result["loop_exit"]["state"], "PASS", result)
        self.assertEqual(result["loops"]["feedback"], "not_run")
        del journal["review_scope"]["dimensions"]["distillation"]
        self.assertFalse(self.validate(tools, journal, profile)["valid"])

    def test_complete_distillation_retains_both_acceptance_states(self):
        tools = load("ui")
        journal, profile = whole_fixture(tools, self.root, "distill")
        result = self.validate(tools, journal, profile)
        self.assertEqual(result["loop_exit"]["state"], "PASS", result)
        self.assertEqual(result["release_state"], "reviewed_for_recorded_scope")

    def test_unscoped_rounds_do_not_upgrade_knowledge_acceptance(self):
        tools = load("ui")
        journal, profile = whole_fixture(tools, self.root, "original")
        extra, _ = whole_fixture(tools, self.root, "distill")
        # Add unscoped claims, without redefining the original task/goal or
        # deleting questions from a previously broader completed fixture.
        journal["rounds"] += [r for r in extra["rounds"] if r["loop"] != "design"]
        journal["transfer_task"] = extra["transfer_task"]
        result = self.validate(tools, journal, profile)
        self.assertEqual(result["loop_exit"]["state"], "PASS", result)
        self.assertEqual(set(result["loops"].values()), {"accepted"})
        self.assertEqual(result["release_state"], "draft")

    def test_interactive_delivery_cannot_omit_or_waive_interaction(self):
        tools = load("motion")
        for omit in [True, False]:
            with self.subTest(omit=omit):
                journal, profile = whole_fixture(tools, self.root)
                # The reference is linear, the new delivery is interactive.
                profile["context"] = {"delivery": "linear"}
                journal["profile_sha256"] = tools.fingerprint(profile)
                journal["review_scope"]["capabilities"] = ["interactive"]
                if not omit:
                    journal["review_scope"]["dimensions"]["design"].append("interaction")
                result = self.validate(tools, journal, profile)
                self.assertFalse(result["valid"])
                needle = "omitted required dimensions" if omit else "cannot be not_applicable: interaction"
                self.assertTrue(any(needle in e for e in result["errors"]), result["errors"])
                self.assertNotEqual(result["loop_exit"]["state"], "PASS")

    def test_capabilities_apply_to_delivery_and_allow_static_work(self):
        tools = load("motion")
        for capabilities in [(), ("interactive",), ("audiovisual",), ("interactive", "audiovisual")]:
            journal, profile = whole_fixture(tools, self.root, capabilities=capabilities)
            profile["context"] = {"delivery": "interactive" if not capabilities else "linear"}
            journal["profile_sha256"] = tools.fingerprint(profile)
            result = self.validate(tools, journal, profile)
            self.assertEqual(result["loop_exit"]["state"], "PASS", result)

    def test_added_delivery_capabilities_do_not_rewrite_historical_applicability(self):
        tools = load("motion")
        historical, _ = whole_fixture(tools, self.root)
        old_rounds = copy.deepcopy(historical["rounds"])
        journal, profile = whole_fixture(tools, self.root,
                                         capabilities=("interactive", "audiovisual"))
        for row in old_rounds:
            row["id"] = "historical-" + row["id"]
        journal["rounds"] = old_rounds + journal["rounds"]
        preserved = copy.deepcopy(old_rounds)
        result = self.validate(tools, journal, profile)
        self.assertEqual(result["loop_exit"]["state"], "PASS", result)
        self.assertEqual(journal["rounds"][:len(old_rounds)], preserved)
        # An old pass cannot excuse a current waiver of the new requirement.
        current = journal["rounds"][-1]
        next(c for c in current["checks"] if c["dimension"] == "interaction")["status"] = "not_applicable"
        result = self.validate(tools, journal, profile)
        self.assertTrue(any("cannot be not_applicable: interaction" in e for e in result["errors"]))
        self.assertNotEqual(result["loop_exit"]["state"], "PASS")

    def test_current_applicability_does_not_clear_an_unrepaired_finding(self):
        tools = load("motion")
        journal, profile = whole_fixture(tools, self.root, capabilities=("interactive",))
        current = copy.deepcopy(journal["rounds"][-1])
        failed = next(c for c in journal["rounds"][-1]["checks"] if c["dimension"] == "interaction")
        failed.update(status="failed", finding={"id": "unresolved-input",
            "diagnosis": "execution", "target": "design_output", "severity": "material",
            "summary": "Synthetic failed real-input fixture"})
        current["id"] = "unsupported-replacement"
        journal["rounds"].append(current)
        result = self.validate(tools, journal, profile)
        self.assertTrue(any("cannot be cleared without an attributed repair" in e for e in result["errors"]))
        self.assertEqual(result["loops"]["design"], "needs_repair")
        self.assertNotEqual(result["loop_exit"]["state"], "PASS")

    def test_unknown_capability_or_checklist_condition_is_rejected(self):
        tools = load("motion")
        journal, profile = whole_fixture(tools, self.root)
        journal["review_scope"]["capabilities"] = ["interactve"]
        self.assertFalse(self.validate(tools, journal, profile)["valid"])
        spec = copy.deepcopy(tools.checklist())
        spec["design"][0]["required_when"] = ["interactve"]
        with self.assertRaisesRegex(ValueError, "Invalid checklist"):
            tools.validate(journal, spec, profile, self.root)

    def test_historical_records_remain_readable_without_new_acceptance(self):
        tools = load("ui")
        for missing in ["checklist_sha256", "assessment_contract", "task_kind", "capabilities"]:
            journal, profile = whole_fixture(tools, self.root)
            del (journal if missing in {"checklist_sha256", "assessment_contract"} else journal["review_scope"])[missing]
            result = self.validate(tools, journal, profile)
            self.assertTrue(result["valid"], result["errors"])
            self.assertEqual(result["loop_exit"]["state"], "UNVERIFIED")

    def test_changed_checklist_does_not_reuse_the_old_pass(self):
        tools = load("ui")
        journal, profile = whole_fixture(tools, self.root)
        spec = copy.deepcopy(tools.checklist()); spec["design"][0]["intent"] += " Changed requirement."
        result = tools.validate(journal, spec, profile, self.root)
        self.assertTrue(result["valid"])
        self.assertNotEqual(result["loop_exit"]["state"], "PASS")
        self.assertTrue(any("fingerprint changed" in gap for gap in result["coverage_review"]["gaps"]))

    def test_maintenance_cannot_issue_a_design_pass(self):
        tools = load("ui")
        journal, profile = whole_fixture(tools, self.root)
        journal["review_scope"]["task_kind"] = "maintain"
        result = self.validate(tools, journal, profile)
        self.assertTrue(result["valid"])
        self.assertNotEqual(result["loop_exit"]["state"], "PASS")


if __name__ == "__main__":
    unittest.main()
