---
name: motion-design-distill
description: >-
  Design original motion, reproduce a temporal reference, or distill motion into
  reusable rules. Use for interactive interface animation, web/slide transitions,
  kinetic typography, motion graphics, product films and other visual sequences.
  Choose UX Motion for interaction or Video Motion for authored sequences.
  Separate event-driven behavior from linear editing; product task logic remains
  with UI, page logic with web, and slide narrative with PPT.
---

# Motion Design Distill

Design how visual information changes over time and why that change serves the
audience. A motion study can be interactive, linear or a clearly scoped mixture.
Resolve `SKILL_ROOT` to this folder. Core helpers use Python 3.9+ and the standard
library; capture, native recording and frame comparison have optional runtimes.

## Task contract

Input: brief or temporal reference, audience, intended meaning, delivery context
and available tools. Output: the requested implementation or export, or evidence-
backed motion rules and a portable consumer skill with scoped review records.
Preserve the requested stack, export format and actual content. Supported subject
matter does not imply an installed renderer for every 3D/video/animation format.
Check the target renderer before promising a native deliverable.

## LOOP gate

Use [task-defined assessment](references/loop/assessment.md): choose and revise
judgment types and criteria for this task; distinguish technical checks, design
judgments and actual effects. Scene checklists are coverage responsibilities.

**Read [execution.md](references/loop/execution.md) now.** Select DISTILL, APPLY,
REPAIR or MAINTAIN. Use the local motion checklist and profile contract. Existing
profile, revision and journal contracts own acceptance; a frame comparison or
render command cannot issue a design PASS.

## Creation, replication or distillation

- Original creation: APPLY directly to DESIGN from the brief; no REMIX required.
- Replication: APPLY with [REMIX](references/toolkit/remix.md) for the requested
  region, sequence and fidelity. Retain residual differences.
- Distillation: DISTILL with REMIX, conditional rules, genuinely new-content
  DESIGN and FEEDBACK. A faithful reconstruction is not independent transfer.

## Distillation method

Read [distill-method.md](references/method/distill-method.md). Connect intention,
subjects, attention, temporal relationships and conditions before collecting
durations. Separate a declared curve, a measured trajectory and an inferred
purpose. Do not turn one successful effect into a universal duration or style.

## 1. Set delivery and ownership

Read [workflow](references/scene/workflow.md) and choose the relevant branch by
the requested output, not the source file extension. Both branches support
original design, scoped replication and distillation; asset lookup is optional.

- [UX Motion / interactive motion](references/scene/interactive.md): actual events, state
  changes, interruption and return paths. UI owns business state, task outcomes
  and focus; motion owns the changing visual expression of those states.
- [Video Motion / linear motion](references/scene/linear.md): authored sequence, cuts, camera,
  typography, rhythm and optional sound cues. A product film cannot establish the
  demonstrated application's actual triggers or backend behavior.

These are two internal workflows, not new skills, modes or LOOPs. They share
timing, trajectory and reconstruction tools. Mixed work scopes both: interactive
video controls need UX Motion and their host, while its authored sequence needs
Video Motion. Keep existing interactive/linear delivery fields and journal
capabilities; a branch label does not replace their actual delivery declaration.

Load a sibling UI/web/PPT skill only when its domain is part of the assignment.
If absent, retain the domain gap explicitly. Local motion helpers work without
siblings; a simple animation does not require a separate full product study.

## 2. Observe and specify

Read [the motion profile](references/records/profile.md) and
[motion reconstruction](references/toolkit/motion-reconstruction.md). Inspect
entry, meaningful intermediate states, settled poses, exit and relevant neighbors.
Bind each track to its subject, sequence, property, coordinate/time basis and
evidence. Keep source time, capture time and implementation time distinct.
Sparse frames establish sampled poses, not the whole trajectory or a UI trigger.

Use the bundled recording, full-decode inspection, frame extraction and comparison
helpers when appropriate. Shared source is maintained once and bundled locally
for independent installation; no dependency on a repository `shared/` path exists
at runtime. Keep original media and optional installed binaries task-local.

## 3. Build and review

Choose motion for attention, continuity, explanation or expression. Compare a
meaningful baseline when challenging timing, camera or choreography. Retain an
intentional departure with its reason; do not auto-normalize expressive work.
Review actual output with [evaluation](references/scene/evaluation.md):

- Interactive: run real input, cancellation/reversal and applicable recovery;
  preserve object identity, readable content, focus ownership and reduced motion.
- Linear: play the complete export, inspect cuts and fast/quiet phases, verify
  framing/text and relevant audio sync in the target aspect/FPS/format.

Declare untested performance, input methods, silent/audio variants and formats.
The optional Reanimate backend measures its supported visual channels, not audio
mixing, every video codec, user experience or automatic export correctness.

## 4. Package and transfer

```sh
python3 "$SKILL_ROOT/scripts/profile_tools.py" validate profile.json
python3 "$SKILL_ROOT/scripts/profile_tools.py" package profile.json \
  --name example-product-motion --out ./distilled-skills
```

Generated skills carry the local motion delivery contract, recipes, starter,
record/LOOP references and measurement tools. They do not contain source media
unless explicitly selected and reviewed for the distribution boundary. Test the
consumer on new content; an author-run demo does not establish independent use.

Report the current LOOP state, actual delivery/context coverage, positive quality
reasons, weakest relationship, strongest objection and remaining gaps. Reopen
affected records on a new objection; preserve failures and immutable prior exports.
Inspect exact package contents and rights separately from design acceptance.
