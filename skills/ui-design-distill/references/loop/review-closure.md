# Review coverage and completion

Use with [the LOOP protocol](loop-protocol.md) in tools and generated skills.
These requirements govern evidence and completion claims; they do not prescribe
alignment, uniform type or regular composition.

## Plan actual subjects and contexts

New journals use version 2. Declare `review_scope` before reviewing:

They also declare journal-level `assessment_contract: 1`; see
[assessment.md](assessment.md). Label each question with an arbitrary task-chosen
`assessment_type` and its `claim_kind`. Evidence declares its actual `claim_kind`
and `criteria_sha256` for covered questions. Checklist dimensions are coverage
anchors, not the task's aesthetic taxonomy. A new type or criterion requires
affected observations to be inspected again, not merely rebound to the same ID.

- `claim`: `local` or `whole_deliverable`; give a concrete `summary`.
- `objectives`: original requirements and their sources, separate from the
  selected review scope. Reconcile each in the intent gate before whole-task exit;
  a completed subset cannot silently replace the original goal.
- `task_kind`: `original`, `replica`, `distill` or `maintain`. For a whole
  deliverable, original requires DESIGN; replica requires scoped source
  DISTILLATION (including fidelity) and DESIGN, without unrelated new-content
  transfer; distill requires DISTILLATION, new-content DESIGN and FEEDBACK.
  MAINTAIN uses technical checks and cannot issue a design LOOP completion.
- `capabilities`: this delivery's `interactive` and/or `audiovisual` capabilities,
  or `[]` when neither applies. Never infer this from the source profile: a linear
  reference can inform a new interactive output. These are auditable declarations,
  not machine discovery of all behavior. Keep `transfer_task` for the actual new
  task used in FEEDBACK; it does not identify the current task kind.
- `subjects`: actual text/information groups, components, pages or other objects.
- `contexts`: relevant widths, states, pages, inputs or delivery environments.
- `dimensions`: selected dimensions per loop. A whole-deliverable claim cannot
  silently drop the scene's required dimensions.
- Mixed deliveries may declare `context_dimensions` before review. Key it by
  every declared context, then every scoped loop. Each cell contains exactly
  `{"dimensions": [...], "reason": "..."}`, naming a unique subset of that loop's
  dimensions and explaining its applicability. Every scoped dimension must occur
  somewhere. For example, interaction may apply to the operated editor and
  temporal readability to its exported film. An empty list needs a reason and
  has no plan items. Each nonempty cell still needs whole, detail and relation
  review. Every plan item must fit its cell. Design integrity still covers every
  context. The checklist governs required loops and checks across the delivery.
  Omitting the map uses the full matrix.
- Web responsive review also supplies `viewport_widths` and binds each context to
  its actual CSS viewport width.

Checklist items may use `required_when: ["interactive"]` or `["audiovisual"]`.
Any listed delivery capability activates the requirement, in addition to fixed
`required: true`. The same resolution governs scope coverage and rejects
`not_applicable` for an activated requirement. Unknown conditions/capabilities
are errors. Local review remains explicitly local and cannot replace whole-task
acceptance. Describe the applicable behaviors inside the criterion; the capability
does not invent a focus, cancellation or audio feature the task does not have.
When a later delivery adds capabilities, retain historical applicability decisions.
The latest check for each loop/dimension must satisfy the current requirements;
an old `not_applicable` does not invalidate a later actual review. A current
`not_applicable` still fails, and prior findings still require attributed repair.

Task kinds describe the requested outcome. Original work can update a task-local
brief/profile; rebuilding existing knowledge can be MAINTAIN. A profile edit or
package command alone does not imply new learning. New source-derived learning
needs DISTILL; report mixed work separately. REPAIR retains the affected task's
kind, delivery capabilities and history.

`init` binds both `profile_sha256` and `checklist_sha256`. Older journals remain
readable, but absent task/capability declarations or an absent/changed checklist
fingerprint cannot inherit current acceptance. Review changed requirements and
affected evidence before updating bindings and reassessing; changing a hash alone
does not perform that review. Preserve the prior journal when migrating history.

`finish` labels its status objects: `loop_exit` and `stop` assess the current task's
declared scope; `release_state` assesses knowledge acceptance across all three
loops with corresponding coverage. An accepted original task can legitimately
have a draft knowledge package. Unscoped round claims cannot upgrade knowledge
acceptance. Read both subjects and the declared task kind when reporting results.

Create `review_plan` items with id, loop, dimension, subjects, context,
`level=whole|detail|relation`, `method=visual|measurement|interaction|file|semantic`,
and criterion. Cover every applicable dimension and the whole focus/path, critical
details and relationships in each active loop/context. A general glance cannot replace inspecting
subjects. Group meaningful objects; do not enumerate pixels.

Separate independently executable branches such as blank-input rejection,
empty-state recovery and unsaved-note choices into distinct plan items, or record
each branch's action, expected result and actual result under the existing item's
observations. Checking one branch cannot close the combined criterion. State any
context-specific exception before execution; discovering a missing probe is a
reason to keep it open, not to reinterpret the criterion. A single probe can still
support several relationships actually inspected together, such as owner, title
and count agreement.

Include expression direction and content necessity. Explain how retained microcopy,
labels and numbers support information, tone or an actual formal relationship.
"Looks designed" and "fills space" are insufficient. Formal text may be valid;
not every word must be functional information.

Choose contexts from actual risks: PPT page types/content/delivery, UI tasks/states/
inputs, web intermediate widths and layout transitions. Endpoints do not prove the
interval. The tool scans bound local HTML/CSS/SCSS integer px min/max-width literals
and requires probes on both sides within the declared range. Identify em/rem,
dynamic styles, container queries and external dependencies manually; the scan is
not exhaustive context discovery.

## Bind evidence to actual revisions

```bash
python3 "$SKILL_ROOT/scripts/loop_tools.py" snapshot ./design-task \
  --files index.html styles.css --out revision.json
```

Add the snapshot to `revisions` and set `delivery_revision` to its id. Include local
inputs and outputs that affect the result, relative to artifact-root. The tool
verifies listed files, not unlisted dependencies, runtime data or remote resources.

For a served interface, on-disk or server hashes do not establish which scripts
the browser actually executed; cached assets can survive a reload. Verify the
loaded entry and asset revision, using a versioned local entry or content-hashed
asset URL when needed. Keep captures with uncertain runtime identity unverified;
do not diagnose a new candidate from a browser still running its predecessor.

Capture with the bundled helper when Chrome or Chromium is available:

```bash
python3 "$SKILL_ROOT/scripts/capture_artifact.py" index.html --out shots/wide.png \
  --width 1280 --height 800 --require-font "Family Name" --artifact-root .
```

It refuses a capture when a required font did not load, flags flat bands at the
edges, and prints `sha256` and `rendered_from` for the evidence record. Pass an image
as input to view it at a display size. Exit 2 means inspect the band, or pass
`--allow-band` when the composition intends it. It renders HTML and images only: a
native PPTX still needs its own export. It proves the capture is usable, not good.

Freeze inputs before rendering. The helper refuses changed input revisions and
layout width/device-scale mismatches; an image's pixel size alone does not prove
the CSS viewport. Some Chrome builds clamp narrow command-line windows. If refused,
use a browser with an explicit viewport override and verify its actual dimensions;
do not crop a wider layout and label it mobile. `pre_capture_viewport` records the
DOM probe stage, whose height can differ from Chrome's later screenshot stage.
Verify the actual rendering viewport when a height-dependent layout is under review.

For external browser captures, inspect the encoded image dimensions as well as
the DOM viewport and device scale before accepting the image. An unexpectedly
cropped or scaled capture cannot establish full-viewport coverage merely because
both DOM read-backs agree. Preserve the mismatch and recapture with a verified
viewport or explicit region. An intentionally cropped detail remains usable only
for its stated region; a full-page export does not prove viewport focus visibility.

Evidence retains id/locator/observed/notes and adds:

- `revision_id`, local `file` and `sha256` for the actual screenshot/trace/result.
- `method`, matching `context` and supported `coverage_ids`.
- `inspection`: captured / inspected / executed.
- `observations`: concrete observations keyed by plan id.
- `rendered_from`: path to sha256 for each capture input, required by the integrity gate.

Visual checks require inspected evidence; other methods require inspected or
executed evidence. Capturing is not inspecting. One screenshot may support several
actually inspected items, with a distinct observation for each. Wide evidence
cannot close narrow checks. Changed evidence, stale revisions and unverified files
cannot close coverage. "Viewed" or "no overflow" cannot replace relationship or
typographic judgment.

## Explore, then regress retained changes

Creative candidates may challenge established relations or add intuitive/random
residuals; see [typography and creativity](../method/type-and-creative.md). Write criteria
around actual tasks and expression, not habitual "all text aligned" rules. If the
candidate reorganizes relationships, update explanations and plans without deleting
real failures. Discarded drafts need not undergo full delivery checks.

A v2 repair declares `impact.subjects`, `impact.contexts`, and `regression_ids`.
Include affected details, relations and whole rechecks; coverage must close on the
current revision with actual observations. New breakpoints/states/neighbors/content
pressures extend the plan. Retained experiments reference final `candidate_revision`.
Fixing one issue does not erase other failures.

Before releasing a test browser, resetting its state or handing back a temporary
viewport, reconcile the declared questions with actual current-version probes in
each context. Identify the precise missing actions or views while the runtime is
still available, then execute the remaining in-scope matrix together. A coverage
count or a test at another width/version does not establish an unperformed probe.
Choose meaningful contexts when planning; do not inflate the matrix with arbitrary
widths, and do not delete a declared requirement after discovering it was missed.

Reconcile repaired findings as well as plan items. For each original failure,
match its actual action sequence, affected context and expected result to a
current-revision executed trace before listing it in `repair.addresses`. A broad
"states passed" observation does not establish every failure routed to that plan
item. Keep unexecuted failure regressions unresolved, even if aggregate coverage
is complete; report the missing probes together before releasing the runtime.
Retain the earlier claims and correction history rather than rewriting them as
if the omitted test had already happened.

## Finish before claiming completion

Complete [the exit assessment](loop-exit.md): intent, positive quality reasons,
weakest subject, strongest objection, integrity and supported convergence. Coverage alone or
fixing the latest complaint is insufficient. Quality/challenge evidence must cover
the same plan questions. Use `reopen` on actual affected journals for new objections;
do not update only a summary or hand-write PASS.

```bash
python3 "$SKILL_ROOT/scripts/loop_tools.py" finish review.json \
  --profile profile.json --artifact-root ./design-task
```

`validate` checks an in-progress record; `finish` gates a completion claim and exits
2 when open. `complete_local` supports only the declared local scope.
`complete_declared_deliverable` depends on selected scene checks. A reviewed skill
package still requires all three loops. Edits invalidate the previous finish claim.

Before finishing rendered work, close the integrity gate in loop-exit.md: declare
the ground and objects, check content, continuity, layering and whole in each
context, test each crossing or crop against its intent, and inspect the export.

Version 1 records remain `legacy_unverified`; a new protocol cannot retroactively
prove past inspection. Start a linked v2 record when needed. Report actual completed
scope, gaps and next work. The tool catches missing/stale evidence, contexts and
regression; it cannot prove honesty, exhaustive scope or correct aesthetic judgment.
