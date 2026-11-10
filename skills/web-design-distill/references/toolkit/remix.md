# REMIX: reconstruct and check a specific reference

Use this workflow for replication and for distillation. Original creation from a
brief goes directly to DESIGN, including creation using an already learned skill.
The [execution contract](../loop/execution.md) owns modes, journals and exit.
REMIX is part of that workflow, not a new journal schema or additional loop.

## Scope before acquisition

Record the source, requested region/mechanism, destination and fidelity target.
In mixed work, identify which component is replicated and which is original.
Distillation reconstructs enough to test each learned mechanism; it does not
require cloning an entire application, book or deck. Choose representative cases
and counterexamples that exercise the claims, and disclose unsampled coverage.
Ordinary fixes and critiques enter REMIX only for a reference-fidelity or
source-learning question. Respect the kind of exclusion: content explicitly
excluded from capture must be omitted; an element excluded only from learning
may remain as necessary context, without extracting or replicating its design.
For example, studying an easing mechanism depicted on an icon does not require
learning the icon's shape.

## Acquire -> reconstruct -> compare -> decide

1. **Acquire actual source evidence.** Inspect layout, objects, labels and relevant
   states. Read adjacent explanations, formulas, code and diagrams as well as the
   artwork. Preserve source attribution and distinguish declared parameters,
   visible states, measured values, inferences and implementation proposals.
2. **Build an executable interpretation.** Source CSS, formulas and stated guards
   can drive implementation immediately. Missing runtime measurements limit
   fidelity claims, not use of a readable specification. Label added keyboard,
   cancellation, focus, reduced-motion or persistence behavior as proposals when
   absent from the source. A static composition is a valid reconstruction target;
   a behavior claim needs an actual state-changing implementation.
3. **Render/run and compare.** Check the whole, details and relationships at the
   declared contexts. For behavior, inspect entry, change, settled, exit and
   relevant recovery states. Compare both the requested source fidelity and
   implemented actions; a toast alone does not prove object mutation. Record
   differences and their effect, rather than replacing the source with a generic
   interface in the same category. A build or algorithm test is not render review.
4. **Repair the responsible layer.** Wrong observation returns to acquisition;
   correct source understood poorly returns to reconstruction. Preserve failed
   evidence. An intentional departure needs a scoped reason and comparison.
5. **Use the result for the requested task.** Replication delivers the replica
   with its fidelity evidence. Distillation turns tested mechanisms into
   conditional rules, then applies them to genuinely new content and runs the
   existing feedback loop. A faithful replica alone does not establish transfer.

If a required reconstruction or comparison cannot run, record the actual gap and
retain a usable draft; do not silently turn skipped REMIX work into acceptance.
Do not force an unrelated reconstruction when the source contains only prose:
test the concrete relationship or mechanism behind the rule being learned.

## Static and dynamic branches

| Evidence need | Acquisition and comparison |
|---|---|
| Composition, typography, spacing or a static formula | Inspect source render/code, reconstruct the relevant relationship, compare renders; recording is unnecessary |
| A local original video or permitted export | Preserve the media hash, inspect its timeline, sample meaningful states and transitions |
| A browser/native player with no usable media export | Use permitted browser capture or the [native single-window pipeline](native-window-recording.md); unavailable export is not proof recording is impossible |
| Entrance, drag, hover, scroll, easing or stagger | Use the [motion pipeline](motion-reconstruction.md), write per-element specs and compare matched sequences |

A screenshot supports its visible state, not unseen interaction. A recorded
tutorial supports the depicted sequence, not the original product's triggers or
backend. Source CSS duration, embedded demonstration-speed labels, player speed,
recording PTS and frame-sampling rate are separate quantities.

## Keep the evidence reviewable

Store restricted source media and reconstruction artifacts in the task's private
directory. Bind source IDs, file hashes, actual capture size/time, playback
observations, inspected keyframes, implementation files and comparison results
through the existing profile/journal contracts. Keep source evidence distinct
from the new-content artifact. Do not package private recordings, signed URLs,
machine paths or source-bound clones into a portable consumer skill.

No recording, decoder, frame metric or source reconstruction issues a LOOP PASS.
Use the existing scoped review, integrity and `loop_tools.py finish` result.
