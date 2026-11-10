# UI transfer test

Review visual expression and task/interaction behavior separately, then test
their combination. Use [component responsibilities](../records/component-responsibilities.md)
to keep the same module/data ownership when a motion specialist is involved.

Use a new product task or object condition within the extracted system, such as
turning a recorded order-view path into a return-review path. State proposed new
behavior as requested design, distinct from what the source was observed to do.

Give the consumer its generated skill and new task/content. Ask it to identify
which existing patterns apply and what is genuinely missing. Test with recorded
or synthetic data in a sandbox; do not touch production accounts.

Evaluate separately:
- Can the intended actor complete the main task with plausible data?
- Are recorded states, transitions and applicable recovery paths complete?
- Do keyboard/focus, control naming, platform affordances and device behavior
  match the target use? Inspect actual behavior, not just DOM appearance.
- Does visual hierarchy help find the next action and distinguish meaningful data?
- Are source values and documented exceptions respected without inventing claims?

Test minimum/typical/large content where it materially changes the chosen pattern.
Take screenshots at relevant widths; a desktop-only source cannot establish mobile
rules. Record guessed extensions. Fix the strongest defects, then re-run affected
paths. Repeated unchanged attempts call for a new hypothesis; report any actual remaining gap. No screenshot
alone establishes task or accessibility success; untested paths stay skipped.

For an existing sidebar refinement, include the before/after geometry and
unchanged-action checks in [sidebar refinement](sidebar-refinement.md). Check
peer font size and radii, column whitespace, icon-label alignment, real line-box
clearance, group spacing and actual hit areas with representative content.

After keyboard navigation or a view rebuild, test arrival and the next Tab or
Shift+Tab as one path. The target can appear correctly while lost focus sends
the next action back to an earlier view or scroll position. Check the actual
focused object, its visible indicator and continued context; a focusable node
in the DOM alone does not establish a usable arrival.

For responsive interfaces that retain selection or scroll position, also test one
continuous session across layout changes. Select or reset an item at one width,
change the layout, then verify that the same object, its draft and its queue
position remain understandable and reachable. Fresh loads and a reset performed
only at the final width do not test retained offsets through reflow. Distinguish
an obsolete programmatic offset from deliberate user scrolling; a repair should
restore necessary context without repeatedly pulling users away from their own
navigation. Record the actual before/change/after path and its recovery.
Use both an editable field and a task action as the focused subject when present;
an input-only reflow check does not establish that the next action stays reachable.

When a child editor saves or fails, inspect the parent surface immediately after
return as well as the stored content on reopening. A draft can persist while its
parent still falsely says "not drafted"; a later navigation that refreshes the
label does not repair the initial feedback. Test any promised attachment or link
by opening the actual destination and checking its object identity and retained
context, rather than treating its displayed name as a working reference.

For controls that promise changes across views, verify the same underlying object
on both sides. Add/remove should agree with membership, selection, list and count,
including repeat actions and an empty collection when supported. A success toast,
or renaming a destination action to "preview" while its entry still promises
"add", does not complete that task. If the source does not show the operation,
mark runnable demo behavior as a local extension and keep its limits explicit.


For the executable review record, follow [loop-protocol.md](../loop/loop-protocol.md).
New logs use adaptive exploration without default four/two repair quotas; explicit
user limits and legacy journal limits remain applicable. Use
[type-and-creative.md](../method/type-and-creative.md) for typeface and creative comparisons.
A convention departure is evaluated by purpose and overall relationships, not
marked failed merely for differing. Record unsupported/missing evidence honestly.
