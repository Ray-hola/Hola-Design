"""Motion sequence identity, temporal provenance and bounded track/cue times."""
import math
import re

SCENE = "motion"
USE_CASE = "interactive animation and linear visual sequences"
DESIGN_RECORDS = ("visual_rules", "motion_rules", "sequences", "tracks", "cues")
RULE_TEXT_FIELDS = {"motion_rules": ("value",)}
RULE_TIME_FIELDS = ("duration_ms", "delay_ms", "stagger_ms")
TEMPORAL_METHODS = {"recording", "frame-sequence", "trace", "interaction", "animation-inspection"}


def consumer_scope(profile):
    if not profile.get("sequences") or not profile.get("tracks"):
        return "partial visual/motion guidance; sequence and trajectory coverage are unverified"
    return USE_CASE + "; retain each record's evidence status and delivery scope"


def number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def validate(profile, review, evidence):
    context = profile.get("context", {})
    if not isinstance(context, dict):
        review.error("context", "context", "Expected a delivery context object")
    elif context.get("delivery", "unspecified") not in {"interactive", "linear", "mixed", "unspecified"}:
        review.error("delivery", "context.delivery", "Choose interactive, linear, mixed or unspecified")
    elif context.get("delivery", "unspecified") == "unspecified":
        review.warn("delivery-unverified", "context.delivery", "The delivery kind is not established")

    def collection(key):
        value = profile.get(key, [])
        # The shared validator reports malformed collections first.
        return value if isinstance(value, list) and all(isinstance(x, dict) for x in value) else []

    sequences, tracks, cues = (collection(k) for k in ["sequences", "tracks", "cues"])
    by_id = {s["id"]: s for s in sequences if isinstance(s.get("id"), str)}

    def temporal(record, at):
        refs = record.get("evidence_ids", [])
        if not isinstance(refs, list) or any(not isinstance(x, str) for x in refs):
            return  # The shared validator reports malformed evidence references.
        if record.get("status") == "observed" and not any(
            evidence.get(eid, {}).get("status") == "observed"
            and evidence.get(eid, {}).get("method") in TEMPORAL_METHODS
            for eid in refs
        ):
            review.error("temporal-not-observed", at, "Static appearance cannot prove an observed temporal sequence")

    def time(value, at, limit=None):
        if value is not None and (not number(value) or value < 0):
            review.error("motion-time", at, "Time must be a nonnegative finite number or null")
        elif number(value) and number(limit) and value > limit:
            review.error("sequence-bounds", at, "Time exceeds its declared sequence duration")

    for i, rule in enumerate(collection("motion_rules")):
        at = "motion_rules[%d]" % i
        fields = [field for field in RULE_TIME_FIELDS if field in rule]
        for field in fields:
            time(rule[field], at + "." + field)
        if fields:
            temporal(rule, at)
        elif isinstance(rule.get("value"), str) and re.search(r"\d+(?:\.\d+)?\s*ms\b", rule["value"], re.I):
            review.warn("unstructured-timing", at, "Move measurable timing into duration_ms/delay_ms/stagger_ms; prose is not a measured trajectory")

    for i, sequence in enumerate(sequences):
        at = "sequences[%d]" % i
        review.text(sequence, "purpose", at)
        if sequence.get("delivery_kind") not in {"interactive", "linear"}:
            review.error("sequence-delivery", at, "A sequence must choose interactive or linear delivery")
        if sequence.get("delivery_kind") == "interactive":
            review.text(sequence, "trigger", at)
        time(sequence.get("duration_ms"), at + ".duration_ms")
        temporal(sequence, at)

    for key, items in [("tracks", tracks), ("cues", cues)]:
        for i, record in enumerate(items):
            at = "%s[%d]" % (key, i)
            ref = record.get("sequence_id")
            sequence = by_id.get(ref) if isinstance(ref, str) else None
            if sequence is None:
                review.error("sequence-reference", at, "Name a recorded sequence ID")
            limit = sequence.get("duration_ms") if sequence else None
            temporal(record, at)
            if key == "tracks":
                for field in ["subject", "property"]:
                    review.text(record, field, at)
                for field in ["from", "to"]:
                    if field not in record:
                        review.error("track-values", at, "Keep explicit from/to values; null means unknown")
                start, end = record.get("start_ms"), record.get("end_ms")
                time(start, at + ".start_ms", limit)
                time(end, at + ".end_ms", limit)
                if (start is None) != (end is None):
                    review.error("track-interval", at, "Keep both interval endpoints or mark both unknown")
                elif number(start) and number(end) and end < start:
                    review.error("track-interval", at, "Track end precedes start")
            else:
                review.text(record, "kind", at)
                review.text(record, "meaning", at)
                time(record.get("at_ms"), at + ".at_ms", limit)
    if not sequences or not tracks:
        review.warn("motion-partial", "tracks", "Sequence/trajectory coverage is incomplete; no executed motion claim")
    return {"sequences": len(sequences), "tracks": len(tracks), "cues": len(cues),
            "scope": "Declared temporal coverage, not playback, UX, audio or transfer certification"}
