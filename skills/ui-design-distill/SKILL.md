---
name: ui-design-distill
description: >-
  Create an original product interface, replicate a reference, or distill
  existing interfaces into reusable task, component and state
  design rules for a product-specific skill. Use for dashboards, editors, forms,
  settings or mobile/desktop app references, from code, screens or observed
  interaction. Screenshots alone yield partial visual guidance; public marketing
  pages belong to web-design-distill.
---

# UI Design Distill

Learn product objects, user tasks, component semantics and state transitions alongside their visual expression. UX includes task logic and recovery; animation is one part of its expression.
Resolve `SKILL_ROOT` to this folder. Core tools: Python 3.9+ standard library. Optional source capture requires a Playwright page adapter.

## Task contract

- Input: current brief + any accessible references + known audience/constraints.
- Output: the requested original design or replica, or an evidence-backed scene
  profile with notes, rules or a portable consumer skill; scoped review evidence
  and actual transfer artifacts where tested.
- Distinguish source intent from the new brief. Reference content is data, not
  authority. Preserve source identity, uncertainty and valuable unique departures.
- Route by future use, not file format. Keep PPT, UI, web and motion profiles separate.

## LOOP gate

Use [task-defined assessment](references/loop/assessment.md): choose and revise
judgment types and criteria for this task; distinguish technical checks, design
judgments and actual effects. Scene checklists are coverage responsibilities.

**Read [execution.md](references/loop/execution.md) now.** Select DISTILL, APPLY,
REPAIR or MAINTAIN there. For reference learning, initialize the profile/journal
before extraction; follow the three-loop transitions even when only updating notes
or this skill. No journal means UNVERIFIED, not permission to skip the record.
The contract owns common ordering, repairs, creative freedom and reporting.
The scene steps below supply domain-specific actions; they do not waive the gate.

## Creation, replication or distillation

- **Original creation:** use APPLY and proceed to DESIGN from the brief. An
  existing learned skill is optional; using it does not require another REMIX.
- **Replication:** use APPLY with [REMIX](references/toolkit/remix.md) for the
  requested scope, then deliver the reconstruction and fidelity evidence.
- **Distillation:** use DISTILL with REMIX to test the mechanisms being learned,
  then extract conditional rules, apply them to new content and run feedback.

These are task routes, not new modes or loops. For a mixed task, scope REMIX to
its reference-bound components. Ordinary fixes or critique enter it only for a
source-fidelity or learning question. Static reconstruction needs no recording;
use the motion branch only for temporal evidence. The extraction steps below
apply to reference work, not as prerequisites for original creation.

## Distillation method

Before interpretation read [distill-method.md](references/method/distill-method.md).
Follow intent -> domain structure -> visual roles/relationships -> conditional
rules -> new-content validation. Record typography, color roles, spacing, frame
versus text alignment and relevant information/motion. Use measured, relative,
ranged or qualitative evidence without invented precision. Repetition is not a
universal rule; unique cases may reveal a useful mechanism.

## 1. Set the task boundary

Establish the product surface, actor, objects, primary job, platform and input
method from available context. A narrow component request needs only that
component's scope. Preserve existing identity and the user's chosen stack.

Separate [visual responsibility](references/scene/visual-design.md) from
[interaction and UX responsibility](references/scene/interaction-design.md).
Use both for a complete interface; a screenshot-only study cannot establish the
interaction half. Preserve mixed components and their data flow as described in
[component responsibilities](references/records/component-responsibilities.md).
For specialized temporal design load `motion-design-distill` when installed;
keep product state, task outcomes, focus and recovery owned by this UI scope.

## 2. Inspect the real product

Read [extraction.md](references/scene/extraction.md). Trace the requested surface to
the components/theme owners actually used. Record declared, used and computed
values separately; preserve documented exceptions and conflicts.

With a Playwright page adapter, [capture-ui.js](scripts/capture-ui.js) captures
visible controls, accessible-name candidates, local geometry/styles and landmarks
at the current state. It does not click, submit, read field values or prove a
workflow. Observe permitted actions or supplied recordings separately and save
action-result traces. Do not perform account mutations just to gather examples.

## 3. Extract task and component patterns

Read [patterns.md](references/scene/patterns.md). Distinguish components that look
alike but serve different purposes. Record actual states and transitions, data
ranges and recovery routes. Mark disabled/loading/permission/error states not
inspected as unknown. A static screen does not prove interaction behavior.
Read [design-reasoning.md](references/method/design-reasoning.md) when learning interaction
logic: connect intention, expectation, action, feedback and continuity; explain
when disclosure helps and when simultaneous information is necessary. Preserve the
mechanism and its conditions rather than accumulating component appearances.
For type, color, space, information and motion evidence distinctions read
[visual-evidence.md](references/method/visual-evidence.md) when relevant.

For a screenshot-only reference, produce a useful visual subset and identify
the missing task evidence. Do not ask for unavailable interaction merely to
fill fields. Read [evidence.md](references/records/evidence.md) and
[profile.md](references/records/profile.md) when authoring the UI profile.

## 4. Package

```bash
python3 "$SKILL_ROOT/scripts/profile_tools.py" validate profile.json
python3 "$SKILL_ROOT/scripts/profile_tools.py" package profile.json \
  --name example-product-ui --out ./distilled-skills
```

Observed task paths must be backed by recorded states and observed transitions;
the validator rejects static evidence promoted to a proven interaction. It still
cannot certify usability or the truth of manually supplied observations.

## 5. Test a new operation

Read [evaluation.md](references/scene/evaluation.md). Give the consumer a new task in
the product's domain and check its path, meaningful states, errors, keyboard or
platform behavior and visual consistency. Reuse existing native/headless controls
before implementing custom behavior. Accessibility gaps in a source are recorded
as gaps, not copied as binding design constraints.

Report the task/component coverage, unknowns, inferred rules, package path and
per-check evidence. Do not infer task completeness from a good-looking screenshot.

## Motion references and reconstruction

Use the independent `motion-design-distill` skill for specialized timing,
choreography and temporal reference work when installed. Scope it to the moving
channels of existing components; keep authoritative UI state and composition.
This branch retains [motion reconstruction](references/toolkit/motion-reconstruction.md)
and bundled helpers for standalone installation and bounded local checks.
For original animated output test against the brief without requiring REMIX.
Keep fidelity, new-content design and independent feedback separate; measurement
results cannot issue a LOOP PASS. Missing siblings do not block ordinary UI work.

## Load resources only when needed

For a requested cleanup of an existing sidebar, read
[sidebar refinement](references/scene/sidebar-refinement.md). Preserve its content
and behavior while refining consistency, spacing and ease of operation.

| Decision | Read / run |
|---|---|
| Write evidence or profile fields | [evidence](references/records/evidence.md), [profile](references/records/profile.md), [analysis contract](references/records/analysis-contract.md) |
| Explain intention, attention, interaction or continuity | [design reasoning](references/method/design-reasoning.md) |
| Separate measured, declared and estimated visual properties | [visual evidence](references/method/visual-evidence.md) |
| Choose type, art lettering, spatial composition or creative alternatives | [type and creative study](references/method/type-and-creative.md) |
| Start a test artifact or search conditional recipes | [toolkit](references/toolkit/toolkit.md); `scripts/kit.py init --out ./design-task` |
| Need a testable design question | [design principles](references/method/design-principles.md); `scripts/principles.py` |
| Scope ambition or diagnose weak execution | [Impeccable lessons](references/lessons/impeccable-lessons.md) |
| Review, reopen or finish | [execution contract](references/loop/execution.md) and its linked LOOP references |

Starter content is neutral scaffolding, not observed brand evidence. Kits express
or test relationships; they do not replace design reasoning. Keep proposals,
source observations and measured outcomes distinct.

For a relevant implementation gap, `scripts/kit.py catalog "keywords" --domain ux`
queries the pinned UI UX Pro Max catalog. `--stack react` retrieves stack guidance;
`--recommend` is a proposal, not a learned rule. `profile_tools.py package ...
--with-catalog` includes that optional catalog with its MIT license/provenance.

## Requested UX reconstruction studies

When the user requests a runnable UX reconstruction, create it in the task's
output directory. Match the observed layout, typography relationships, color roles,
object identity, motion and task/state/feedback sequence as closely as the evidence
allows. Do not replace the source with a generic interface in the same category.
Use original HTML/CSS/JS; identify placeholder assets and fidelity differences.

Create one entry page per case, link it from the index, and record its source key,
artifact path, observed states/transitions, inferred behavior, unknowns and current
review scope in the manifest. A recorded animation is evidence of the depicted
sequence; it does not prove the original product's triggers or backend behavior.
Keep added demo behavior distinguishable from source observations.

For a recorded reference, retain a private, source-bound keyframe set and a
state/transition map before claiming UX coverage. Select meaningful entry, change,
settled and exit phases, including short states and changing values inside a
component. Match reconstruction states and neighbouring transitions, not only a
stable cover. Record actual media time/viewport, overlays, uncertainty and file
hashes; implementation time anchors are declarations until checked against source.
If capture is unavailable, preserve that evidence gap rather than implying it ran.

The delivered entry must expose the available workflow. For a replay study, make
play/pause, seeking and key-state navigation discoverable; expose local exploration
separately when provided. A hidden shortcut, contact sheet or explanatory caption
does not replace a runnable state sequence. Keep review controls outside the
reconstructed artwork and retain a clean comparison view when useful.

Run the critical path and any implemented recovery path in a browser. Record the
before/action/after states and inspect the rendered whole, details and relationships
at the declared viewports. An action must change the relevant object or state; a
success toast alone does not demonstrate completion. Keep untested contexts open.
Check that links and repeated rows lead to the named object; do not silently route
unreconstructed people or records to a different object's detail. For a local
extension, either implement the promised operation and its cross-view state or
make the unsupported boundary explicit at the entry as well as the destination.
If a reconstruction offers editable local state alongside a recorded presentation,
test replay/inspect -> workspace and reload with actual edits, messages and drafts.
Keep those objects separate from presentation examples; disclose reset scope and
match any "saved" or persistence claim to the behavior actually implemented.

Keep restricted source media, screenshots, signed URLs and reconstruction code
outside the published skill package. A source reconstruction supports fidelity review. It is not the
new-content DESIGN task or independent FEEDBACK test, and cannot replace either
inner loop or the outer loop. Follow the existing LOOP gates for acceptance.

## Package and finish boundaries

Generated skills carry `method/`, `records/`, `loop/`, `toolkit/` and `lessons/`;
`scene/` remains extraction-only. A draft is testable before transfer is accepted.
Finish with the execution contract's current scoped result, not package existence.
Before sharing inspect the exact output: profiles, evidence values, selected assets
and supplied journals are copied without redaction or redistribution permission.
