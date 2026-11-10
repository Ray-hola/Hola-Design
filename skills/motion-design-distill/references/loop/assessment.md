# Task-defined assessment

LOOP provides a revisable way to judge work, not one universal aesthetic standard.
Choose assessment types, concrete criteria and priorities from this task's intent,
explicit constraints, subject and use context. Types may be added, split, merged or
reinterpreted when the work or new evidence warrants it. No taxonomy, type count,
style or metric is mandatory.

Useful starting questions include purpose/effect, content/relationships,
expression/form, time/experience, integrity/delivery and evidence/challenge. These
are prompts, not six required categories. Readability does not require every mark
to be equally large or clear; continuity does not forbid cuts. Judge what a choice
does, what must survive and whether its cost is worth the intended benefit. Revise
the standard as well as the work when justified.

## Distinguish evidence roles

`claim_kind` identifies what a conclusion asserts. These roles are not aesthetic
types or additional LOOPs:

| Kind | Supported conclusion | What does not follow |
| --- | --- | --- |
| `technical` | Executed file, render, geometry, decoding, playback or operation checks in the measured environment | Expression, narrative quality, clarity or audience benefit |
| `design` | Attributed inspection/comparison of actual form, meaning and temporal relationships against this brief | Measured user outcomes or universal superiority |
| `effect` | Actual situated outcome observations appropriate to the claim: task behavior, interpretation, user feedback or other results | Benefits beyond the sampled people, tasks and contexts |

An artifact can support several roles through distinct observations. Its file
extension does not decide its role. A report or playback log is not automatically
a design inspection. To judge cadence, review the temporal sequence; a contact
sheet establishes sampled poses and relationships. Intent is not an observed
effect. Labels and fingerprints are declarations, not machine proof of truth/taste.

An audience experiment is not required for every design. Choose an outcome method
only when the claim needs it; do not invent an effect claim to fill a form. If no
effect was tested/claimed, report that limit. Design can still be judged for its
declared purpose. Missing required evidence cannot be renamed a tradeoff.

## Record task-specific questions

Declare the original task first in `review_scope.objectives`: each objective has
an `id`, the actual `requirement`, and its `source` (user request or approved brief).
Decompose it enough to expose omitted deliverables, learning/application/feedback
work and any explicit exclusions. Do not replace it with the subset already built.
An approved scope change preserves the earlier requirement and its reason.
The effective objectives are the original brief or a genuinely user-approved
revision. For an approved cancellation/replacement, retain the old journal and
link it from the revised brief/source; the canceled unmet objective stays unmet
in history rather than being falsely marked met or blocking the new task forever.
The tool cannot authenticate a claimed approval; use the actual user instruction.

New journals declare `assessment_contract: 1`. Each `review_plan` item supplies:

- `assessment_type`: any nonempty task-chosen label, in any language. No global
  enumeration; one type may span dimensions, and one dimension may contain many
  types/questions.
- `claim_kind`: `technical`, `design` or `effect` for this particular conclusion.
- Existing criterion, parts, subjects, context, method and level: the actual
  question and falsifying condition, not a universal style command.

Scene `dimension` IDs remain coverage anchors for responsibilities such as
traceability, source fidelity, delivery and integrity. They do not classify all
quality or replace concrete task questions. Conditional delivery requirements
still apply.

Evidence retains its file/observations/revision binding and adds `claim_kind` and
`criteria_sha256`, a mapping from each covered plan ID to that exact item's hash.
Obtain question hashes with:

```sh
python3 "$SKILL_ROOT/scripts/loop_tools.py" criteria-template review.json
```

Attach the corresponding role/hash only after actual execution or inspection.
The command neither observes work nor renews acceptance. The checker rejects a
technical record used for design/effect and stale question bindings. It cannot
detect a falsely relabeled observation; the reviewer must inspect its substance.

## Revise without rewriting history

Preserve the old journal/output. Before a new objection or changing a judged type
or criterion, `reopen` affected plan IDs and record why. Its round retains
`prior_criteria` and the revoked assessment. Explain whether the standard was
unsuitable, the implementation failed, or a claim exceeded evidence. Do not alter
explicit user constraints without authorization or lower a requirement for PASS.

Inspect the changed questions and affected relationships/neighbors. Renaming,
merging or splitting types or changing criteria changes hashes; old observations
do not silently become new evidence. Keep relevant comparisons, then update the
actual evidence and exit assessment. A hash update alone is not review.
Question IDs retain identity while an objection is open. Merging type labels does
not require deleting questions. If replacing question identities, preserve the
old record and explicitly carry the unresolved objection into the new review;
the current gate deliberately refuses to erase an open finding by removing its ID.

Historical journals remain readable and their original conclusions remain history.
Current tools report gaps for a missing assessment contract until affected claims
are classified/rechecked. Never bulk-migrate passes by filling labels/hashes.
Reassessment reports distinguish technical results retained, design judgments
retained/revised, unknown effects and the current overall state. An independent
evaluator's unfinished record stays unfinished.

## Check the original goal before exiting

In `exit_assessment.gates.intent.objectives`, account for each original objective
once, using its ID, `objective_sha256`, `result=met|unmet|unknown`, concrete
`observation`, and the relevant `plan_ids`/`evidence_ids`. `met` needs actual covered
questions and corresponding evidence. Missing rows or changed objectives cannot
inherit a prior completion claim. `exit-template` opens unanswered rows.

`finish` reports `task_completion` separately from `loop_exit` and `release_state`.
Whole-deliverable PASS requires the original objectives to be complete. A local
review may pass while the task remains incomplete; report both. Never call that
local result the completion of the original request. The checker verifies declared
links, not whether the agent faithfully understood the original request; scope
review remains necessary.

When an asset's acceptance is superseded, point its current acceptance reference
to the reassessment and retain the old reference as history. Do not edit an
immutable package to make its historical conclusion look current. An observed
mechanical result in an asset's effects field is not automatically a user benefit.
