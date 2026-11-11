#!/usr/bin/env python3
"""Coverage and artifact-freshness checks. Does not certify a visual judgment."""
import hashlib
import json
from pathlib import Path
import re

METHODS = {"visual", "measurement", "interaction", "file", "semantic"}
LEVELS = {"whole", "detail", "relation"}
VISUAL_DIMENSIONS = {"typography", "whitespace", "hierarchy", "color", "visual", "render"}
INTEGRITY_ASPECTS = ("content", "continuity", "layering", "whole")
TASK_LOOPS = {"original": ("design",), "replica": ("distillation", "design"),
              "distill": ("distillation", "design", "feedback"), "maintain": ()}
CAPABILITIES = {"interactive", "audiovisual"}
CLAIM_KINDS = {"technical", "design", "effect"}


def criterion_fingerprint(item):
    """Bind an observation to the exact task question, including its chosen type."""
    return digest(item)


def is_required(check, scope):
    """Resolve fixed/conditional requirements from this delivery, never its source."""
    fixed = check.get("required", False)
    conditions = check.get("required_when", [])
    if type(fixed) is not bool or not isinstance(conditions, list) or any(
        not isinstance(c, str) or c not in CAPABILITIES for c in conditions
    ):
        raise ValueError("Invalid checklist required/required_when declaration")
    capabilities = scope.get("capabilities", []) if isinstance(scope, dict) else []
    capabilities = capabilities if isinstance(capabilities, list) else []
    return fixed or any(c in capabilities for c in conditions)


def digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def confined(root, relative):
    path = Path(relative)
    resolved = (root / path).resolve()
    if path.is_absolute() or ".." in path.parts or not resolved.is_relative_to(root.resolve()):
        raise ValueError("Review artifact must stay inside --artifact-root: " + str(relative))
    return resolved


def snapshot(root, paths):
    root = Path(root).resolve()
    if not paths or len(set(paths)) != len(paths):
        raise ValueError("Snapshot requires unique relative file paths")
    files = [{"path": p, "sha256": hashlib.sha256(confined(root, p).read_bytes()).hexdigest()} for p in sorted(paths)]
    return {"id": digest(files), "files": files}


def objective_audit(journal, coverage):
    """Keep the original task separate from a locally passing review scope."""
    scope = journal.get("review_scope")
    scope = scope if isinstance(scope, dict) else {}
    objectives = scope.get("objectives")
    unknown, unfinished, checked = [], [], []
    if not isinstance(objectives, list) or not objectives:
        return {"state": "UNVERIFIED", "objectives": [], "reasons": ["Original task objectives are not declared"]}
    ids = [o.get("id") for o in objectives if isinstance(o, dict)]
    if (len(ids) != len(objectives) or any(not isinstance(i, str) or not i.strip() for i in ids)
        or len(ids) != len(set(ids))):
        return {"state": "UNVERIFIED", "objectives": [], "reasons": ["Task objectives need unique nonempty IDs"]}
    assessment = journal.get("exit_assessment")
    assessment = assessment if isinstance(assessment, dict) else {}
    gates = assessment.get("gates");gates = gates if isinstance(gates, dict) else {}
    intent = gates.get("intent");intent = intent if isinstance(intent, dict) else {}
    assessment_current = (assessment.get("revision_id") == journal.get("delivery_revision")
        and bool(journal.get("delivery_revision"))
        and assessment.get("review_sha256") == digest({k:v for k,v in journal.items() if k != "exit_assessment"}))
    results = intent.get("objectives", [])
    if not isinstance(results, list):results = []
    result_ids = [r.get("id") for r in results if isinstance(r, dict)]
    if len(result_ids) != len(results) or len(result_ids) != len(set(map(str, result_ids))) or set(map(str, result_ids)) != set(ids):
        unknown.append("Account for every original task objective exactly once")
    evidence = {e.get("id"):e for e in journal.get("evidence", []) if isinstance(e, dict)}
    cells = {c["id"]:c for c in coverage.get("cells", []) if c.get("covered")}
    for objective in objectives:
        oid = objective["id"]
        reasons = []
        if any(not isinstance(objective.get(f), str) or not objective[f].strip() for f in ["requirement", "source"]):
            reasons.append("Original requirement and source are required")
        row = next((r for r in results if isinstance(r, dict) and r.get("id") == oid), {})
        state = row.get("result", "unknown")
        if state == "unmet":unfinished.append(oid + ": original task objective is not complete")
        elif state != "met":reasons.append("Objective completion is unverified")
        if not isinstance(row.get("observation"), str) or not row["observation"].strip():reasons.append("Actual completion observation is missing")
        if row.get("objective_sha256") != digest(objective):reasons.append("Original objective changed or is unbound")
        if state == "met" and not assessment_current:
            reasons.append("Task completion assessment has a stale revision or review binding")
        if state == "met" and not coverage.get("final_revision_verified"):
            reasons.append("Original task completion needs the current bound final revision")
        if state == "met" and intent.get("status") != "pass":
            reasons.append("Original task completion conflicts with the unresolved intent judgment")
        pids, refs = row.get("plan_ids", []), row.get("evidence_ids", [])
        if state == "met" and (not isinstance(pids,list) or not pids or not isinstance(refs,list) or not refs
            or any(not isinstance(p, str) or p not in cells or not set(cells[p].get("evidence_ids", [])).intersection(r for r in refs if isinstance(r,str)) for p in pids)
            or any(not isinstance(e,str) or e not in evidence for e in refs)):
            reasons.append("A completed objective needs its actual covered questions and evidence")
        unknown.extend(oid + ": " + r for r in reasons)
        checked.append({"id":oid,"requirement":objective.get("requirement"),"result":state,"verified":state == "met" and not reasons})
    if intent.get("status") == "fail":unfinished.append("Intent gate reports the task is not satisfied")
    if not coverage.get("complete"):unknown.append("Original task completion needs its declared review coverage closed")
    return {"state":"HOLD" if unfinished else "UNVERIFIED" if unknown else "PASS", "objectives":checked,
            "reasons":unfinished+unknown,
            "meaning":"Original task completion, separate from a local LOOP PASS; declarations still need human scope/evidence review."}


def dimensions_by_context(raw, contexts, dimensions, errors):
    """Validate the optional context → loop map; missing cells never grant coverage."""
    selected = {}
    if not isinstance(raw, dict):
        errors.append("context_dimensions must be an object keyed by declared contexts")
        return selected
    names = [name for name in contexts if isinstance(name, str)]
    if set(raw) != set(names):
        errors.append("context_dimensions must contain exactly the declared contexts")
    assigned = {loop: set() for loop in dimensions}
    for context in names:
        row = raw.get(context)
        if not isinstance(row, dict) or set(row) != set(dimensions):
            errors.append(f"context_dimensions/{context} must contain exactly the declared loops")
            continue
        for loop, declared in dimensions.items():
            cell = row[loop]
            location = f"context_dimensions/{context}/{loop}"
            if not isinstance(cell, dict) or set(cell) != {"dimensions", "reason"}:
                errors.append(location + " needs dimensions and reason")
                continue
            if not isinstance(cell["reason"], str) or not cell["reason"].strip():
                errors.append(location + " needs a nonempty reason")
            active = cell["dimensions"]
            if (not isinstance(declared, list) or not isinstance(active, list)
                or any(not isinstance(d, str) or d not in declared for d in active)
                or len(active) != len(set(active))):
                errors.append(location + " needs a unique subset of the loop's scoped dimensions")
                continue
            if loop == "design" and "integrity" in declared and "integrity" not in active:
                errors.append(location + ": design/integrity applies to every context")
            selected[context, loop] = active
            assigned[loop].update(active)
    for loop, declared in dimensions.items():
        if isinstance(declared, list):
            for dim in declared:
                if isinstance(dim, str) and dim not in assigned[loop]:
                    errors.append(f"Scoped dimension has no applicable context: {loop}/{dim}")
    return selected


def audit(journal, spec, artifact_root=None):
    errors, gaps = [], []
    if journal.get("version") == 1:
        return {"valid": True, "complete": False, "state": "legacy_unverified", "errors": [],
                "gaps": ["Legacy journal lacks coverage/inspection/artifact binding; retain its history but do not claim a complete current review"]}

    def text(x):
        return isinstance(x, str) and bool(x.strip())

    def strings(x):
        return isinstance(x, list) and bool(x) and all(text(v) for v in x) and len(set(x)) == len(x)

    def table(key):
        rows = journal.get(key, [])
        if not isinstance(rows, list) or any(not isinstance(x, dict) for x in rows):
            errors.append(key + " must be an array of objects");return {}
        ids = [r.get("id") for r in rows]
        if any(not text(x) for x in ids) or len(set(map(str, ids))) != len(ids):
            errors.append(key + " requires unique string ids");return {}
        return {x["id"]: x for x in rows}

    scope = journal.get("review_scope")
    if not isinstance(scope, dict) or not scope:
        return {"valid": True, "complete": False, "state": "not_planned", "errors": [], "gaps": ["Declare review_scope, review_plan and the final artifact revision before claiming coverage"]}
    assessment_contract = journal.get("assessment_contract")
    if assessment_contract is None:
        gaps.append("Historical journal has no task-defined assessment contract; reclassify claims and recheck affected evidence before a current PASS")
    elif type(assessment_contract) is not int or assessment_contract != 1:
        errors.append("Unsupported assessment_contract; expected 1")
    for field in ["summary", "claim"]:
        if not text(scope.get(field)):errors.append("review_scope needs " + field)
    if scope.get("claim") not in {"local", "whole_deliverable"}:errors.append("Scope claim is local or whole_deliverable")
    kind = scope.get("task_kind")
    if kind is None:
        gaps.append("Declare review_scope.task_kind; historical scope has no current task contract")
    elif not isinstance(kind, str) or kind not in TASK_LOOPS:
        errors.append("Task kind must be original, replica, distill or maintain")
    elif kind == "maintain":
        gaps.append("MAINTAIN uses technical checks, not a design LOOP completion signal")
    capabilities = scope.get("capabilities")
    if capabilities is None:
        gaps.append("Declare this delivery's review_scope.capabilities, including an empty list for static work")
    elif (not isinstance(capabilities, list) or any(not isinstance(c, str) or c not in CAPABILITIES for c in capabilities)
          or len(set(map(str, capabilities))) != len(capabilities)):
        errors.append("Capabilities must be unique interactive/audiovisual declarations for this delivery")
    if journal.get("checklist_sha256") is None:
        gaps.append("Historical journal has no checklist fingerprint; current protocol is unverified")
    elif journal.get("checklist_sha256") != digest(spec):
        gaps.append("Checklist fingerprint changed; review the affected requirements before reassessing")
    for field in ["subjects", "contexts"]:
        if not strings(scope.get(field)):errors.append("Scope needs unique nonempty " + field)
    dimensions = scope.get("dimensions", {})
    if not isinstance(dimensions, dict) or not dimensions:
        errors.append("Scope needs dimensions grouped by loop");dimensions = {}
    if scope.get("claim") == "whole_deliverable" and isinstance(kind, str) and kind in TASK_LOOPS:
        missing = set(TASK_LOOPS[kind]) - set(dimensions)
        if missing:errors.append("Whole-deliverable " + kind + " scope omitted required loops: " + ", ".join(sorted(missing)))
    for loop, dims in dimensions.items():
        known = {x["id"] for x in spec.get(loop, [])}
        if not strings(dims) or any(x not in known for x in dims):errors.append("Unknown/empty scoped dimensions in " + loop)
        if scope.get("claim") == "whole_deliverable" and isinstance(dims, list):
            if not {x["id"] for x in spec.get(loop, []) if is_required(x, scope)}.issubset(dims):
                errors.append("Whole-deliverable scope omitted required dimensions in " + loop)
    plan, revisions = table("review_plan"), table("revisions")
    subjects = scope.get("subjects", []) if isinstance(scope.get("subjects"), list) else []
    contexts = scope.get("contexts", []) if isinstance(scope.get("contexts"), list) else []
    applicable = None
    if "context_dimensions" in scope:
        applicable = dimensions_by_context(scope["context_dimensions"], contexts, dimensions, errors)
    for pid, item in plan.items():
        if not strings(item.get("subjects")) or any(x not in subjects for x in item.get("subjects", [])):errors.append(pid + ": unknown/missing subjects")
        if item.get("context") not in contexts:errors.append(pid + ": unknown context")
        if item.get("loop") not in dimensions or item.get("dimension") not in dimensions.get(item.get("loop"), []):errors.append(pid + ": dimension outside declared scope")
        if applicable is not None and text(item.get("context")) and text(item.get("loop")):
            if item.get("dimension") not in applicable.get((item["context"], item["loop"]), []):
                errors.append(pid + ": dimension outside declared context_dimensions")
        if item.get("method") not in METHODS or item.get("level") not in LEVELS:errors.append(pid + ": declare method and whole/detail/relation level")
        if (item.get("loop") == "design" and item.get("dimension") in VISUAL_DIMENSIONS
            and (assessment_contract != 1 or item.get("claim_kind") == "design")
            and item.get("method") != "visual"):
            errors.append(pid + ": a visual design judgment requires visual inspection")
        if not text(item.get("criterion")):errors.append(pid + ": concrete criterion required")
        if assessment_contract == 1:
            if not text(item.get("assessment_type")):
                errors.append(pid + ": choose a task-specific assessment_type (no fixed taxonomy)")
            if not isinstance(item.get("claim_kind"), str) or item["claim_kind"] not in CLAIM_KINDS:
                errors.append(pid + ": claim_kind must distinguish technical, design or effect")
    for loop, dims in dimensions.items():
        if not isinstance(dims, list):continue
        for context in contexts:
            active = dims
            if applicable is not None:
                active = applicable.get((context, loop), []) if text(context) else []
                if not active:
                    continue
            rows = [p for p in plan.values() if p.get("loop") == loop and p.get("context") == context]
            for dim in active:
                if not any(p.get("dimension") == dim for p in rows):gaps.append(f"Unplanned dimension/context: {loop}/{dim}/{context}")
            for level in LEVELS:
                if not any(p.get("level") == level for p in rows):gaps.append(f"Unplanned {level} review: {loop}/{context}")
                if loop == "design" and any(d in VISUAL_DIMENSIONS or d == "responsive" for d in active):
                    if not any(p.get("level") == level and p.get("method") == "visual" for p in rows):gaps.append(f"No actual visual {level} pass planned: {context}")
            for subject in subjects:
                if not any(subject in p.get("subjects", []) and p.get("level") != "whole" for p in rows):gaps.append(f"Subject only glanced at or unplanned: {subject}/{context}")
    for rid, rev in revisions.items():
        files = rev.get("files")
        good = isinstance(files, list) and bool(files) and all(isinstance(f, dict) and text(f.get("path")) and text(f.get("sha256")) for f in files)
        if not good or rid != digest(files):errors.append("Invalid artifact snapshot: " + rid)
    delivery = journal.get("delivery_revision")
    if delivery not in revisions:gaps.append("No known final delivery_revision")
    root = Path(artifact_root).resolve() if artifact_root is not None else None
    final_revision_verified = root is not None and delivery in revisions
    if root is None:
        gaps.append("Final artifact hashes not verified; pass --artifact-root")
    elif delivery in revisions:
        for entry in revisions[delivery].get("files", []):
            try:
                if hashlib.sha256(confined(root, entry["path"]).read_bytes()).hexdigest() != entry["sha256"]:
                    final_revision_verified = False
                    gaps.append("Final output changed after review: " + entry["path"])
            except (OSError, ValueError, KeyError) as e:
                final_revision_verified = False;errors.append(str(e))
    if spec.get("scene") == "web" and "responsive" in dimensions.get("design", []):
        widths = scope.get("viewport_widths", {})
        valid_widths = isinstance(widths, dict) and all(type(widths.get(c)) is int and widths[c] > 0 for c in contexts)
        if not valid_widths:
            gaps.append("Responsive scope needs actual viewport_widths for every declared context")
        else:
            values = {widths[c] for c in contexts}
            low, high = min(values), max(values)
            if high-low > 2 and not any(low < w < high for w in values):gaps.append("Responsive scope omitted an interior viewport")
            probes = set()
            if root is not None and delivery in revisions:
                for entry in revisions[delivery].get("files", []):
                    if Path(entry["path"]).suffix.lower() not in {".html", ".css", ".scss"}:continue
                    try:source = confined(root, entry["path"]).read_text(encoding="utf-8")
                    except (OSError, ValueError):continue
                    for header in re.findall(r"@media\b([^{}]+)\{", source, re.I):
                        for kind, boundary in re.findall(r"(min|max)-width\s*:\s*(\d+)px", header, re.I):
                            boundary = int(boundary)
                            pair = [boundary-1, boundary] if kind.lower() == "min" else [boundary, boundary+1]
                            probes.update(w for w in pair if low <= w <= high)
            missing = sorted(probes-values)
            if missing:gaps.append("Declared CSS transition probes missing: " + ", ".join(map(str, missing)))
    evidence = {e.get("id"): e for e in journal.get("evidence", []) if isinstance(e, dict) and text(e.get("id"))}
    latest = {}
    for round in journal.get("rounds", []):
        if not isinstance(round, dict):continue
        loop = round.get("loop")
        latest[loop] = round
        repair = round.get("repair")
        if repair is not None:
            impact = repair.get("impact", {}) if isinstance(repair, dict) else {}
            if not isinstance(impact, dict):impact = {}
            changed, affected = impact.get("subjects"), impact.get("contexts")
            if not strings(changed) or any(x not in subjects for x in changed or []):gaps.append("Repair lacks known changed subjects: " + str(round.get("id")));continue
            if not strings(affected) or any(x not in contexts for x in affected or []):gaps.append("Repair lacks known affected contexts: " + str(round.get("id")));continue
            expected = {pid for pid,p in plan.items() if p.get("loop") == loop and p.get("context") in affected and (p.get("level") == "whole" or any(s in p.get("subjects", []) for s in changed))}
            regressions = impact.get("regression_ids", [])
            if not isinstance(regressions, list) or not expected.issubset(set(map(str, regressions))):gaps.append("Repair did not plan affected detail/relations/whole regressions: " + str(round.get("id")))

    hash_results = {}

    def inspected(e, pid, item):
        if e.get("revision_id") != delivery:return False, "stale_revision"
        if e.get("context") != item.get("context"):return False, "wrong_context"
        if pid not in e.get("coverage_ids", []):return False, "not_targeted"
        if e.get("method") != item.get("method"):return False, "wrong_method"
        if assessment_contract == 1:
            if e.get("claim_kind") != item.get("claim_kind"):
                return False, "claim_kind_mismatch"
            bindings = e.get("criteria_sha256")
            if not isinstance(bindings, dict) or bindings.get(pid) != criterion_fingerprint(item):
                return False, "criterion_changed_or_unbound"
        status = e.get("inspection")
        if item.get("method") == "visual" and status != "inspected":return False, "captured_not_inspected"
        if item.get("method") != "visual" and status not in {"inspected", "executed"}:return False, "not_executed"
        if not text(e.get("notes")):return False, "no_observation_notes"
        observations = e.get("observations", {})
        if not isinstance(observations, dict) or not text(observations.get(pid)):return False, "no_target_observation"
        path, sha = e.get("file"), e.get("sha256")
        if not text(path) or not text(sha):return False, "unbound_evidence_file"
        if root is None:return False, "artifact_root_unverified"
        key = (path, sha)
        if key not in hash_results:
            try:hash_results[key] = hashlib.sha256(confined(root, path).read_bytes()).hexdigest() == sha
            except (OSError, ValueError):hash_results[key] = False
        return (True, "inspected") if hash_results[key] else (False, "evidence_file_changed")

    cells = []
    for pid, item in plan.items():
        checks = latest.get(item.get("loop"), {}).get("checks", [])
        check = next((c for c in checks if isinstance(c, dict) and c.get("dimension") == item.get("dimension")), {})
        matched, reasons, matched_evidence = False, set(), []
        if check.get("status") == "passed":
            for eid in check.get("evidence_ids", []):
                e = evidence.get(eid, {})
                ok, why = inspected(e, pid, item)
                reasons.add(why)
                if ok:
                    matched = True;matched_evidence.append(eid)
        else:reasons.add("missing_or_unpassed_check")
        cells.append({"id": pid, "covered": matched, "evidence_ids": matched_evidence,
                      "reasons": [] if matched else sorted(reasons)})
        if not matched:gaps.append("Review requirement incomplete: " + pid)
    for ex in journal.get("experiments", []):
        if isinstance(ex, dict) and ex.get("decision") == "keep" and ex.get("candidate_revision") != delivery:
            gaps.append("Kept experiment does not bind the final candidate: " + str(ex.get("id")))
    complete = not errors and not gaps and bool(plan)
    return {"valid": not errors, "complete": complete,
            "state": ("complete_local" if scope.get("claim") == "local" else "complete_declared_deliverable") if complete else "incomplete",
            "claim": scope.get("claim"), "errors": errors, "gaps": gaps, "cells": cells,
            "final_revision_verified": final_revision_verified,
            "assessment": {"contract": assessment_contract,
                "types": sorted({p["assessment_type"] for p in plan.values() if isinstance(p.get("assessment_type"), str)}),
                "claim_kinds": {kind: {"planned": sum(p.get("claim_kind") == kind for p in plan.values()),
                    "covered": sum(plan[c["id"]].get("claim_kind") == kind and c["covered"] for c in cells)}
                    for kind in sorted(CLAIM_KINDS)},
                "meaning": "Task-defined types and exact-criterion bindings; claim kinds distinguish evidence roles, not aesthetic categories. Labels cannot prove evidence truth or actual effect."},
            "meaning": "Checks declared coverage, inspection metadata and local hashes; cannot prove the inventory is exhaustive, inspection occurred, or a design judgment is correct."}


def integrity_required(scope):
    """Rendered work needs the gate; a source-only distillation review does not."""
    dimensions = scope.get("dimensions") if isinstance(scope, dict) else None
    return isinstance(scope, dict) and (scope.get("claim") == "whole_deliverable" or (isinstance(dimensions, dict) and "design" in dimensions))


def integrity_audit(journal, coverage, artifact_root=None):
    """Return PASS/HOLD/UNVERIFIED for declared objects, contexts and the final revision.

    Crossing, overlap, rotation and clipping stay allowed: each is judged by its
    stated intent and observed result. Records cannot prove honesty or exhaustiveness.
    """
    work, gaps = [], []
    scope = journal.get("review_scope") if isinstance(journal.get("review_scope"), dict) else {}
    assessment = journal.get("exit_assessment") if isinstance(journal.get("exit_assessment"), dict) else {}
    gates = assessment.get("gates") if isinstance(assessment.get("gates"), dict) else {}
    gate = gates.get("integrity") if isinstance(gates.get("integrity"), dict) else {}

    def text(x):
        return isinstance(x, str) and bool(x.strip())

    def ids(x):
        return x if isinstance(x, list) and all(isinstance(v, str) for v in x) else []

    def rows(key):
        value = gate.get(key)
        return [x for x in value if isinstance(x, dict)] if isinstance(value, list) else []

    def result():
        state = "HOLD" if work else "UNVERIFIED" if gaps else "PASS"
        return {"state": state, "reasons": work + gaps}

    if not gate:
        gaps.append("Integrity not established; earlier records do not inherit this gate")
        return result()
    subjects = scope.get("subjects") if isinstance(scope.get("subjects"), list) else []
    contexts = scope.get("contexts") if isinstance(scope.get("contexts"), list) else []
    delivery = journal.get("delivery_revision")
    revisions = {r.get("id"): r for r in journal.get("revisions", []) if isinstance(r, dict)}
    files = {f.get("path"): f.get("sha256") for f in revisions.get(delivery, {}).get("files", []) if isinstance(f, dict)}
    plan = {p.get("id"): p for p in journal.get("review_plan", []) if isinstance(p, dict)}
    evidence = {e.get("id"): e for e in journal.get("evidence", []) if isinstance(e, dict)}
    cells = {c.get("id"): c for c in coverage.get("cells", []) if c.get("covered")}
    root = Path(artifact_root).resolve() if artifact_root is not None else None
    for path, sha in files.items():
        try:
            if root is not None and hashlib.sha256(confined(root, path).read_bytes()).hexdigest() != sha:
                gaps.append("Final file changed after review; recheck it: " + str(path))
        except (OSError, ValueError, TypeError):gaps.append("Final file unavailable: " + str(path))

    # Index actual file identities once, rather than stat every evidence pair for
    # each gate reference. Device/inode equality is the same test as samefile().
    capture_identity, capture_records = {}, {}
    if root is not None:
        for eid, item in evidence.items():
            try:
                info = confined(root, item["file"]).stat()
            except (OSError, ValueError, KeyError, TypeError):
                continue
            identity = (info.st_dev, info.st_ino)
            capture_identity[eid] = identity
            capture_records.setdefault(identity, []).append(item)

    def evidence_problem(eid):
        """Name why evidence cannot show the delivered bytes; None when it can."""
        e = evidence.get(eid)
        if not isinstance(e, dict):return "unknown evidence " + str(eid)
        if e.get("revision_id") != delivery:return "stale revision in " + eid
        sources = e.get("rendered_from")
        if not isinstance(sources, dict) or not sources:return "no rendered_from in " + eid
        if any(files.get(path) != sha for path, sha in sources.items()):return "rendered_from differs from the final revision in " + eid
        if root is None:return "artifact root unverified for " + eid
        try:
            if hashlib.sha256(confined(root, e["file"]).read_bytes()).hexdigest() != e["sha256"]:return "evidence file changed: " + eid
        except (OSError, ValueError, KeyError, TypeError):return "evidence file unavailable: " + eid
        # Rebinding the same capture file is stale evidence. Distinct fresh captures
        # may have identical pixels when an edit affects another state or viewport.
        for other in capture_records.get(capture_identity.get(eid), []):
            if other is e or other.get("rendered_from") == sources:continue
            return "capture file was recorded for other inputs (old screenshot): " + eid
        return None

    def bound(record, label, context=None, aspect=None):
        pids, refs = ids(record.get("plan_ids")), ids(record.get("evidence_ids"))
        if not pids or not refs:
            gaps.append(label + " needs plan_ids and evidence_ids");return False
        good = True
        for pid in pids:
            item = plan.get(pid)
            if pid not in cells or not isinstance(item, dict):
                gaps.append(label + " rests on an uncovered plan item: " + pid);good = False;continue
            if item.get("loop") != "design" or item.get("dimension") != "integrity":
                gaps.append(label + " must use a design/integrity plan item: " + pid);good = False
            if context is not None and item.get("context") != context:
                gaps.append(label + " uses evidence from another context: " + pid);good = False
            if aspect in {"continuity", "layering", "whole"} and item.get("method") != "visual":
                gaps.append(label + " requires visual inspection: " + pid);good = False
            if aspect == "whole" and item.get("level") != "whole":
                gaps.append(label + " must recheck the whole composition: " + pid);good = False
            if not set(cells[pid].get("evidence_ids", [])).intersection(refs):
                gaps.append(label + " evidence does not cover " + pid);good = False
        for eid in refs:
            problem = evidence_problem(eid)
            if problem:
                gaps.append(label + ": " + problem);good = False
        return good

    inventory = rows("inventory")
    item_ids = {i.get("id") for i in inventory if text(i.get("id")) and text(i.get("summary"))}
    if len(item_ids) != len(inventory) or not inventory:gaps.append("Integrity inventory needs unique objects with id and summary")
    if not any(i.get("role") == "ground" for i in inventory):gaps.append("Integrity inventory omitted the background/ground layer")
    listed = {i.get("subject") for i in inventory}
    for subject in subjects:
        if subject not in listed:gaps.append("Integrity inventory omitted a declared subject: " + str(subject))
    for i in inventory:
        if i.get("subject") not in subjects:gaps.append("Integrity object has no declared subject: " + str(i.get("id")))

    seen = {(c, a): set() for c in contexts for a in INTEGRITY_ASPECTS}
    for n, check in enumerate(rows("checks")):
        context, aspect, label = check.get("context"), check.get("aspect"), "Integrity check %s" % check.get("id", n)
        if aspect not in INTEGRITY_ASPECTS or context not in contexts:
            gaps.append(label + " needs a known aspect and declared context");continue
        outcome = check.get("result")
        if outcome == "defect":
            work.append(label + " found a defect: " + str(check.get("observation", "unspecified")));continue
        if outcome != "closed":
            gaps.append(label + " is unresolved");continue
        if not text(check.get("observation")):
            gaps.append(label + " needs an observed result");continue
        if bound(check, label, context, aspect):seen[(context, aspect)].update(ids(check.get("item_ids")))
    for (context, aspect), items in seen.items():
        missing = item_ids - items
        if missing:gaps.append("Integrity not checked for %s/%s: %s" % (context, aspect, ", ".join(sorted(missing))))

    for n, treatment in enumerate(rows("treatments")):
        label = "Treatment %s" % treatment.get("id", n)
        items = ids(treatment.get("item_ids"))
        if not items or not set(items).issubset(item_ids):gaps.append(label + " must name known objects")
        for field in ("kind", "intent", "must_preserve", "reject_if"):
            if not text(treatment.get(field)):gaps.append(label + " needs " + field + "; stated intent alone cannot pass")
        results = {r.get("context"): r for r in treatment.get("results", []) if isinstance(r, dict)} if isinstance(treatment.get("results"), list) else {}
        for context in contexts:
            row = results.get(context)
            if row is None:
                gaps.append(label + " has no observed result in " + str(context));continue
            if row.get("result") == "fails":
                work.append(label + " does not hold in %s: %s" % (context, row.get("observation", "unspecified")));continue
            if row.get("result") != "holds":
                gaps.append(label + " is unresolved in " + str(context));continue
            if not text(row.get("observation")) or row.get("observation").strip() == str(treatment.get("intent")).strip():
                gaps.append(label + " needs an observation of the effect in " + str(context));continue
            bound(row, label, context)

    exports = rows("exports")
    if not exports:gaps.append("Integrity needs export records comparing final output with its source")
    for n, export in enumerate(exports):
        label = "Export %s" % export.get("output", n)
        output, sources = export.get("output"), ids(export.get("sources"))
        if output not in files or not sources or any(s not in files for s in sources):
            gaps.append(label + " output and sources must belong to the final revision");continue
        outcome = export.get("result")
        if outcome == "differs":
            work.append(label + " differs from its source: " + str(export.get("observation", "unspecified")));continue
        if outcome != "matches" or not text(export.get("observation")) or not text(export.get("method")):
            gaps.append(label + " needs a method, an observation and a match result");continue
        if bound(export, label):
            if not any(output in evidence.get(eid, {}).get("rendered_from", {}) for eid in ids(export.get("evidence_ids"))):
                gaps.append(label + " was not inspected from the exported file itself")
    return result()
