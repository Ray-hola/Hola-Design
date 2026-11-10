# UX Motion: interactive motion

Design dynamic expression for actual input and state changes. A recorded tutorial
can be a source for this branch; the requested interaction determines the route.
For original work start from the task/state relationship without requiring an
asset or reference reconstruction. UX here means interaction motion, while the
host owns task logic, information architecture, state truth and focus policy.

Start with authoritative state and a meaningful trigger: focus, hover, input,
scroll or a completed domain action. Record the UI contract before timing it:
stable subject ID, initial/final state, success/error ownership and the caller's
input/focus. Keep the host's current layout/data as the source of truth.

Design for direction and continuity: which anchor stays still, which subject
travels, what enters/exits, and whether motion helps the user connect the states.
Specify only relevant channels: transform, opacity, mask, material, camera or
layout. Record coordinate basis, trigger-relative delays and interruption rules.
Geometry of a hit area, menu intent retention and keyboard navigation remain
interaction responsibilities even when they use timers.

Run the actual triggering input, repeated input, mid-flight cancel/reversal and
settled return. Check stale completions after update/destroy, neighbor identity,
focus and the next action. Retain useful pending/error feedback without implying
service acceptance. A decorative exit ghost must not become an extra data object
or reachable control. Test reduced motion without changing task outcomes.

Performance and platform claims need the actual target. A 390px viewport does
not establish physical touch; a video of dragging does not prove pointer capture
or keyboard sorting. Source accessibility gaps remain gaps, not requirements.
