# Interface interaction and UX responsibility

Own actor goals, information architecture, object identity, task flow, states,
input semantics, permission, truthful feedback, errors, recovery and focus.
UX remains broader than animation. An interface with no motion still needs a
coherent task and recoverable behavior. Read [patterns](patterns.md) and
[evaluation](evaluation.md) for the existing evidence and test contracts.

Record before/action/after, the actual object and the next usable action. A menu
intent timer is interaction logic; a spring curve is motion expression. Delete
and Undo change a collection; an exit ghost only depicts the change. A pending
animation does not authorize a success label or prove remote cancellation.

Coordinate with [visual design](visual-design.md) so state meaning, hit areas and
visible focus survive layout changes. If temporal design is in scope, use the
motion skill for tracks and choreography while retaining the host's authoritative
data, callbacks and focus policy. Agree trigger, subject ID, result, interruption,
late completion and disposal. If that sibling is unavailable, use the bundled
local motion guide for a bounded implementation and disclose any missing scope.

Keep actual composed modules together. Do not move an entire chat, menu or card
component into motion because it animates. Test semantic state independently of
decoration, then review the combined operation, including reduced motion and the
next Tab. See [component responsibilities](../records/component-responsibilities.md).
