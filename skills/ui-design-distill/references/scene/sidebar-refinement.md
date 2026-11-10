# Refine an existing sidebar

Use this when the task is to improve an existing sidebar's consistency and ease
of operation while retaining the product's current style. These are user-supplied
refinement preferences, not findings from a reference corpus or a browser-tested
template. A new navigation architecture or a visual redesign needs its own brief.

## Preserve the working baseline

Keep the content, order, destinations, available actions, selection state and
existing interactions. Reuse the current palette, typography, corner treatment
and spacing vocabulary. Inspect the actual component and token owners before
editing; prefer an existing token over a new isolated value. Do not add labels,
reorder groups, remove controls or change behavior merely to make rows align.
Keep visible hover, selected, disabled and keyboard-focus distinctions.

## Align peers and preserve hierarchy

- Use the same existing font size for peer sidebar items. Maintain an established
  heading/body hierarchy; do not enlarge or shrink individual labels to make them
  fit. Treat mixed sizes among otherwise equivalent rows as a consistency issue.
- Give panels at the same structural level the same corner radius. Nested surfaces
  can require a different radius to maintain an equal inset; peer consistency does
  not mean copying the outer radius into every inner boundary.
- In a two-column sidebar, align corresponding edge padding and whitespace rhythm.
  Keep the left and right padding of comparable panels consistent. Equal whitespace
  does not require equal column widths or identical row counts.
- Make supporting icons optically slightly smaller than their accompanying text.
  Compare the visible glyphs, not only their nominal font or SVG boxes. Keep the
  existing icon family and meaning; this rule does not request new icon artwork.
- Use one icon-to-label gap for equivalent rows. Align icon slots and text starts
  so different glyph widths do not create a wandering label column. A text-only
  row can preserve that alignment without a fake decorative icon.

## Fit content and make the row easy to operate

A row must contain the real text line box plus intentional top and bottom
padding. Check that glyphs, descenders, badges and focus indicators are not clipped.
For supported wrapping or secondary text, allow the row to grow; do not reduce the
font size or remove vertical breathing room to force a fixed height. For deliberate
truncation, preserve the existing way to read the complete label.

Keep the interactive target comfortably large for the declared input devices.
Where a row represents one action, make the padded row activate that same action,
not just its icon or text. A smaller icon must not shrink the hit area. Where a
row has separate actions, retain separate, non-overlapping controls and their
keyboard order; do not wrap nested buttons in another interactive element.
Choose dimensions from the existing system and applicable platform requirements,
then check the actual clickable boundary and keyboard behavior. Visual padding
alone does not prove the hit target is large enough.

## Use spacing to express grouping

Reuse a coherent set of spacing tokens for panel insets, row padding, icon-label
gaps, sibling gaps and group gaps. Apply the same token to the same relationship;
do not force all relationships to share one distance. The gap between groups
should be larger than the gap within a group so membership is visible before
adding extra borders or containers. Keep corresponding groups aligned across
columns where their structure permits it.

Do not invent a universal pixel scale, icon-to-text ratio, radius or fixed row
height from this preference. Reconcile the existing spacing rules first. If long
content or narrow layouts need an exception, explain the relationship and keep
the exception consistent instead of adding row-specific offsets.

## Check the actual sidebar

Compare before and after using the same content, viewport, selection and scroll
position. Inspect the whole sidebar, a representative row and the relationships
between groups and columns. Use short and long labels, supported wrapping/badges,
and the relevant narrow layout or zoom setting. Verify peer font sizes/radii,
edge padding, icon-label alignment, line-box clearance, larger group gaps and
the actual clickable area. Follow keyboard focus with the next Tab or Shift+Tab.

Confirm that every retained destination/action still reaches the same object and
that hover, selection, disabled state and focus remain distinguishable. Record
unexecuted viewport/input cases as unverified. A token audit or screenshot alone
does not demonstrate successful interaction. Ordinary sidebar refinement enters
APPLY or REPAIR; it does not require REMIX unless source fidelity or new reference
learning is part of the task.
