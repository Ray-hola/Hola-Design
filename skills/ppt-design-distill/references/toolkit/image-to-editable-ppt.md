# Reconstruct approved slide visuals as editable PowerPoint

Take the exact images and page order approved in [PPT production](ppt-production.md),
plus the brief, verified copy, source data and available original assets. Preserve
the approved visual as the comparison target. Use the available PPTX authoring and
rendering tools. Keep working files in the task directory.

## Inventory before building

For each slide, record its canvas, aspect ratio, and visible objects in a page
manifest or equivalent build data. For each object capture its source bounds,
layer order, content or asset source, and intended PowerPoint representation.
Mark omissions and unresolved content explicitly. For text, OCR can suggest
wording and bounds. Verify against the brief and image, including units, CJK
characters, footnotes and line breaks. Use a consistent size for each text role
and compare glyph sizes and wrapping in the actual export.

Resolve object sources in this order:

1. **Background.** Rebuild simple fills and rules natively. Reuse a clean local
   background region when available. For complex imagery with overlapping labels,
   repair only the affected region before adding editable labels. Verify its
   visual identity and geometry against the approved image.
2. **Independent assets.** Prefer matching original icons or illustrations. For
   unavailable complex assets, isolate a faithful crop or mask, or use image
   editing to separate several assets on a sheet. Space them apart on a removable
   background, isolate each complete object with alpha and reconcile the results
   against the inventory for missing strokes, halos, identity and scale. Keep
   photos, complex illustrations and approved raster exceptions as separately
   replaceable images with recorded provenance.
3. **Native objects.** Rebuild copy as text boxes, comparison grids as native
   tables, and simple diagrams as shapes, rules and connectors. Build native charts
   when the authoring tool supports the chart and the data can be verified. Use
   the brief and underlying data to resolve values. If a chart's values cannot be
   recovered, record the gap and resolve it before claiming native chart delivery.
   If a bounded image is an acceptable exception, record its editability limit.
   Preserve the grouping and visual hierarchy approved by the user.

An intact slide screenshot, including one with editable text overlaid, fails the
editable reconstruction. Keep one visible instance of each label. A raster asset
can be moved, resized or replaced, while its pixels remain part of the image.

## Check each page and the assembled deck

Reopen and render the exported PPTX at the approved aspect ratio. Compare actual
output with the approved images at the intended viewing size. Inspect density,
reading order, hierarchy, content, data, wrapping, clipping, alignment and
spacing. Repair affected pages and recheck the assembled deck and its page order.

Read back the PPTX objects or inspect them in an editor. Verify the actual
text, table cells, chart data where applicable, and editable diagram structure.
Confirm each intended raster asset is independently selectable and matches its
inventory entry. Keep the confirmed input, rendered output, object findings and
known limits with the task review. Report any check that could not be performed.

## Method source

Adapted the page inventory, background/asset/native reconstruction order,
asset-sheet separation, and per-page plus deck verification from ningzimu's
`image-to-editable-ppt-skill` at `b7be494e31a0ed56ef98716891db5474606b8cdf`
([page decisions](https://github.com/ningzimu/image-to-editable-ppt-skill/blob/b7be494e31a0ed56ef98716891db5474606b8cdf/skills/image-to-editable-ppt/references/page-decision-tree.md),
[deck finalizer](https://github.com/ningzimu/image-to-editable-ppt-skill/blob/b7be494e31a0ed56ef98716891db5474606b8cdf/skills/image-to-editable-ppt/cli/editppt/runtime/finalize_deck_run.py),
[MIT license](https://github.com/ningzimu/image-to-editable-ppt-skill/blob/b7be494e31a0ed56ef98716891db5474606b8cdf/LICENSE)).
This is an independent workflow description. The upstream runtime and example
assets are not bundled or required.
