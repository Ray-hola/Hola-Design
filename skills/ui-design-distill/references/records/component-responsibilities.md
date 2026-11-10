# Component responsibilities and composition

Responsibility is a view into a component, not an instruction to duplicate or
move its runtime. Keep one owner of business state, stable IDs and callbacks.
Visual and motion adapters consume that state. Removing decoration must not
change task success, object identity, Undo or focus policy.

| Mechanism | Visual responsibility | Interaction / UX responsibility | Motion responsibility when present |
| --- | --- | --- | --- |
| action-buttons | Priority, label, hit area, focus indicator | Enabled/pending/result truth, real handler and duplicate guard | Press, progress and result transitions |
| safe-menu | Rows, two-column footprint, selected/focus styling | Intent corridor, keyboard entry/return, selection and close | Reveal/dismiss choreography |
| image-texture | Generated texture, tones, opacity and geometry | Mode/settings controls, validation and restore | Optional parameter transition; static texture remains visual |
| nested-surface | Inset/radius relationship and content fit | Caller content lifetime and atomic update | Optional geometry interpolation |
| reorder-list | Item, insertion and selection cues | Stable-ID ordering, pickup/commit/cancel and focus | Preview travel and neighbor settling |
| layered-cards | Stack, typography and revealed content | Disclosure, Escape and accessible expanded state | Layer rotation, stagger and interruption |
| reading-card | Real text, hierarchy, language and wrapping | Status disclosure, action and focus | Optional disclosure transition |
| document-navigation | Columns, sheet and readable article | Page/section identity, reading position, focus and next action | Optional sheet/scroll transition |
| contextual-overlay | Placement, material and readable controls | Mode semantics, draft, confirmation, modal focus and Undo | Entry/exit and interruption |
| adaptive-glass | Material recipe, backdrop and readable ink | Valid input, fallback and caller content ownership | Optional material change |
| motion | Host content and coordinate space | Authoritative trigger/result, cancellation and disposal | Timing, easing, transform/opacity and continuity |
| chat-thread | Message layout, material and readable text | Identity, draft, send/result, deletion/Undo and focus | Material entry/exit, ghost and neighbor settling |
| content-wave | Shared content/snapshot geometry and palette | Explicit trigger/cancel and no fabricated business result | Wave trajectory, lens/rings and temporal feedback |
| command-palette | Results, hierarchy and narrow fit | Query/provider intent, stale result rejection and return focus | Optional appearance/selection transitions |

For a multi-module workbench, retain shared object IDs and the existing data flow
between ordering, current selection, reading, actions, confirmation and Undo.
A motion change must not create a second collection, replace domain callbacks
with animation promises or make old feedback describe a newly selected object.

When reorganizing documentation, preserve runtime entry paths, exports and
historical captures/journals/hashes. Record an ownership map beside the existing
private study; do not rewrite its accepted version or promote unverified source
fidelity/independent transfer. Actual runtime edits require affected regression
and a new revision, not a renamed old acceptance record.
