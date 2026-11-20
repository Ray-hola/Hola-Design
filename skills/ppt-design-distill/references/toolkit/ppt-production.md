# PPT production

## Generate the complete slide

Set the slide's message, evidence, reading order and intended aspect ratio before
generation. Give ImageGen the actual copy, numbers, units, figure relationships,
and relevant references. Generate the full slide canvas, including the typography,
graphics and arrangement. For a multi-slide deck, use the accepted reference
direction across slides while letting content determine the page structure.

For consulting reports, establish hierarchy with typography, a shared alignment
grid, whitespace and selective accents. Use a table when readers need to compare
the same fields, and use only the lines needed to make that comparison clear.
Choose visuals that support the message or identify a subject. Use relevant icons
from a supplied template or the private asset library when the task calls for
them. Record their source and prefer the SVG with its transparent PNG fallback
when inserting them as separate assets.

Reject a consulting slide if its distinct information roles are all expressed
as repeated rectangular cards or frames. Choose each graphic form by the
relationship it expresses. For example, use numbered markers for steps, a
labeled conceptual diagram for a decision mechanism, and aligned rows for
results that share fields. A rectangular table or frame can earn its place
through a comparison or boundary the reader needs to see.

Inspect the full image at the intended size. Read back the title, figures,
units, chart labels and key conditions, and check that graphical comparisons
reflect the data. Correct meaningful errors and inspect the new render.
Save the reviewed draft and prompt with the task.

## Review density and hierarchy together

For a consulting page, identify the reader's decision or comparison and the
evidence needed to make it. Group that evidence by what each group does in the
argument. Use aligned rows for comparison, a labeled span for shared scope,
or ordered regions for a sequence. Give the main evidence enough room, then
place details beside the group they explain.

Review the actual render in two passes:

1. Scan the title and group headings. Check whether they expose the page's
   main point and show where to look next. Check the preceding and following
   slides when a single argument spans pages.
2. Follow one key finding to its exact evidence and the related decision or
   next step. Check that units, thresholds, exceptions and the longest cells
   remain readable at the intended size.

Use source pages of the same type to gauge capacity. If the main path is
unclear, compare a revision with the same facts and simpler grouping. If a
detail is cramped, first adjust its space, remove repetition, or move optional
detail to a linked page. Preserve facts the reader needs to make the decision.

## Use HTML when ImageGen is unavailable

Compose one fixed-size HTML frame per slide using actual content and render it
in a browser at the intended dimensions. Check reading order, information
density, alignment, contrast and the longest content. Fix defects before export.
Save the HTML, assets and rendered frames with the task.

## Review with the user before conversion

Show the actual rendered page or deck revision. Use the user's feedback to revise
the visual, check the affected pages and show the new revision. For a generated
deck, approval can cover one page, a group of pages or the full deck. An explicit
instruction to convert a specific existing image approves that image as input.
Record the user's confirmation, covered page IDs, and the exact image paths and
content hashes in the task record. Use the same handoff for the HTML fallback.

Keep unapproved pages at visual review. Internal review, silence and feedback on
an earlier revision cannot authorize conversion. If an approved design changes,
review the changed pages again. A conversion repair that restores the approved
visual can be verified against that same input.

For an image-only request, deliver the image. For an editable presentation, take
the approved visual into [image-to-editable PowerPoint](image-to-editable-ppt.md).
Record visual approval and exported file verification as separate evidence under
the existing execution contract.
