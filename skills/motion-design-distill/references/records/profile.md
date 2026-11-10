# Motion profile contract

JSON scene is `motion`; shared statuses and evidence rules are in
[evidence.md](evidence.md). Required common records: identity.name, sources and
evidence. A static storyboard is valid partial evidence, not observed motion.

- `context`: delivery `interactive`, `linear`, `mixed` or `unspecified`, audience,
  intended meaning, medium/platform, renderer and target export requirements.
  This describes the reference/profile context; declare a new task's actual
  delivery capabilities in the journal's `review_scope`, separately.
- `visual_rules`: existing shared visual representation records when relevant.
- `motion_rules`: id/status/evidence_ids and nonempty `value` describing the rule,
  with conditional purpose/when/choice and counterexample or unknown as relevant.
  Unknown content uses status `unknown` and explicit `value: null`.
  Optional `duration_ms`, `delay_ms`, `stagger_ms` are nonnegative finite numbers
  or null when unknown. Observed rules with these structured fields need observed
  temporal evidence, using the same methods as sequences/tracks/cues. Source CSS
  timing can remain declared. Timing written only as prose (e.g. `500ms`) warns
  about missing structure; text matching cannot establish all temporal claims.
- `sequences`: id/status/evidence_ids, purpose, delivery_kind (`interactive` or
  `linear`), optional nonnegative finite duration_ms. Interactive sequences name
  their trigger; preserve unobserved interruption conditions as unknowns.
- `tracks`: id/status/evidence_ids, sequence_id, subject and property; `from` and
  `to` are explicit values, possibly null for an unknown. `start_ms` and `end_ms`
  are paired nonnegative finite times or omitted/null when unknown; end is not
  before start or beyond a known sequence duration. Record easing, units and
  coordinate basis with the task spec. Zero duration may describe an actual cut.
- `cues`: id/status/evidence_ids, sequence_id, kind, meaning and optional at_ms,
  for sound, captions, cuts or milestones. Known times stay in sequence bounds.
- decisions, checks, unknowns, artifacts follow the shared contract.

Observed sequences/tracks/cues require observed temporal evidence with method
`recording`, `frame-sequence`, `trace`, `interaction` or `animation-inspection`.
This checks declared provenance categories, not their truth or sufficient sample
density. A frame sequence proves only its sampled values. A declared CSS timing
can remain declared without falsely implying actual execution. A movie does not
prove the demonstrated product's executable workflow.

Detailed keyframes, source offsets and capture settings live in linked evidence
and the per-element motion spec used by [the reconstruction pipeline](../toolkit/motion-reconstruction.md).
These records are not an all-format renderer schema. Packaging copies references
without redaction or permission; review media, private data and source rights.
