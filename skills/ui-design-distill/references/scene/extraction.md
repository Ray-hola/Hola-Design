# Product interface evidence

Keep visual evidence and executed interaction evidence in distinct records,
following [visual design](visual-design.md) and [interaction design](interaction-design.md).
Motion sampling adds temporal evidence; it does not replace either record.

Identify one coherent surface and task. Establish actual theme/component owners
by imports, props, runtime style or supplied design documentation. Separate
current implementation from drafts and abandoned systems. Record exceptions.

Source code exposes declarations and potential behavior. Inspect rendered and
used values when possible; neither file proximity nor a shared class name proves
a connection. DOM capture supports local appearance, not intent or full state.

scripts/capture-ui.js is a Playwright run-code expression. Run at a recorded
viewport for each inspected state. It scans semantic controls and explicit roles,
not a marketing-section taxonomy or minimum viewport-width threshold. It skips
field values, hidden elements and password content. Still treat visible product
text as potentially private and keep captures in the authorized workspace.

Observe permitted actions and record action, precondition, before/after state,
visible result, input method, role and evidence. Prefer supplied recordings or a
sandbox fixture for mutations. Do not execute a payment, delete, send or account
change merely to collect its state. Mark those transitions uninspected instead.

A screenshot can establish a visible empty/error state. It cannot prove which
action caused it, that a control works, or which role can access it. A recording
or observed action-result pair can support transitions; document incomplete cases.
For recordings, bind observations to a frame or approximate time and the depicted
phase. Separate a cover/overview, intermediate reveal, settled evidence, draft,
commit and result when these occur. A counter value alone does not identify a
state: the same value can coexist with different prompts, references or actions.
Check relevant neighbouring phases before calling a value final, a token present
throughout, or two observations contradictory. Compare counts, visible marks,
action labels and communication status together. Distinguish camera/editing
choreography from demonstrated in-product behavior; neither proves backend effects.
Sparse timestamps can miss a brief page between two similar views. Watch the
sequence continuously, then inspect short transitions and intermediate pages;
"not seen in sampled frames" does not establish that a state is absent. Revise
the state inventory when a later sample supplies contrary evidence.
For a requested UX reconstruction, retain actual source keyframes privately with
their time/context and byte bindings. Cover meaningful entry/change/settled/exit
relations rather than collecting a fixed number of screenshots. A stable pose can
match while its entering trajectory, reveal, counters or next state are wrong.
Link the frames to a state/transition map and distinguish source observation,
reported evidence, implementation declarations and local extensions.
For recording timestamps, apply the readiness checks in
[evidence.md](../records/evidence.md); a target time alone does not prove the
displayed frame has changed.
When only pictures exist, distill a partial visual/structural reference and keep
the missing workflow coverage in unknowns. Do not reconstruct imaginary behavior.
