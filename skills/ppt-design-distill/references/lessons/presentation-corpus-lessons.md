# Presentation corpus lessons

Read when choosing a deck's density, title system, navigation or page patterns,
or when interpreting a business presentation reference. These lessons come from
one private study. They are candidates to test, not rules of a new reference and
not a house style. Evidence from the current reference and brief takes priority.

## Review state

The historical study skipped LOOP. On 2026-11-02 a new distillation pass
reinspected rendered pages from all 34 sources and mapped each lesson below to
page evidence; [the status record](presentation-corpus-status.json) lists the
evidence IDs, what was confirmed, what was narrowed and what was dropped. That
pass covers source fidelity. On 2026-11-03 the design and feedback loops ran as
author tests: a self-read budget pre-read in Chinese and a live ward talk in
English, both with invented content, rendered and reviewed. The review is
recorded for that scope only. It is not independent, no real audience saw the
decks, and native PPTX output and motion were not tested. Notes marked "our own
application test" come from those runs, not from the sources. Recipe status
`proposed` still describes possible application.

## What was studied and how far it reaches

- 34 business presentations: 26 PPTX and 8 PDF, about 1,200 rendered pages. They
  cover promotion reviews, strategy reviews, organization and market research,
  investor and executive talks, customer exchanges, teaching and template kits.
- Saved PPTX parses cover titles, geometry, declared styles, charts, tables,
  notes and transitions. The reinspection viewed about 75 pages at 800 px,
  chosen to test each lesson, plus contact sheets. Contact sheets show structure,
  not small-text legibility, and the sample is targeted, not exhaustive.
- The sources are private and are not distributed. This file keeps relationships
  in our own words, without their content, names, figures, logos or page images.
- The collector labeled these decks high quality. No audience or business outcome
  was measured, so every stated effect below is an inference.
- Many decks share one organization's templates. Repetition across them is weak
  evidence: their shared blue palette, for example, is not a lesson about color.
- Rendering substituted fonts, so typeface character, tight text fit and clipped
  titles were not attributed to the sources. Animation was not played.

## 1. Let the reading situation set density

Density followed how a deck is consumed more than its topic. Counts use each deck's
upper-middle sorted character count per slide outside tables (for an even number
of slides, this is not the average of the two middle values), so table-heavy decks read denser than
shown; one research deck that was mostly tables measured about 20 and is left out.

| Situation | Text outside tables | Job of a page | Typical proof |
|---|---|---|---|
| Executive or technical live talk | About 55-175 | Carry one spoken step | Statement, product image, demo still, one metric |
| Customer exchange | About 75-125 | Make the offer relevant to this audience | Case, architecture, customer result |
| Promotion or level review | About 140-470 | Show judgment and scope for evaluators | Timeline, result, self-assessment |
| Strategy pre-read or review | About 80-735 | Replace a document and support decisions | Target table, matrix, goal tree |
| Research or benchmark report | About 120-685 | Stand alone without a presenter | Comparison, org chart, cited source |
| Investor roadshow | About 155 | Tie market evidence to the plan | Market curve, policy marker, footnote |

The counts are file declarations; the page views agree with the contrast. Live
talks used two-line statement pages and single large figures, while pre-reads
held five-column plans in very small type. Decide this first. The same
700-character page can suit a pre-read and fail on stage. One file labeled for
screen projection still carried dense tables, which suggests a label does not
change density unless the pages are rewritten.

## 2. Choose a title system on purpose

Outside the template kits, parsed PPTX titles had per-deck upper-middle lengths of about 13-43
characters; titles not in placeholders were missed. Forms observed:

| Form | Use when | Limit |
|---|---|---|
| Full-sentence claim | The reader should get the argument from titles alone | Two lines at most; both three-line titles inspected crowded the content, though substituted fonts may have lengthened them |
| `Label &#124; claim` or `Label: claim` | A long review needs both location and argument | The label must stay a stable vocabulary, or it adds noise |
| `Track - segment &#124; claim` | Research spans a hierarchy of topics | Depth costs title width |
| Short topic | The presenter supplies the claim, or the page is a catalog entry | Self-read users lose the argument |
| Statement page | A spoken turn deserves the whole screen | Loses force if most pages use it |

Decks often mixed forms: one roadshow used short topics for some pages and full
claims for its market pages. Test by reading only the titles in order. If this
yields an argument, the title system works for a self-read deck. Topic titles can
still be right for a keynote.

## 3. Keep the reader located across many pages

Long decks used visible position devices instead of relying on page numbers:

- **Agenda recap:** the same agenda returns with the current section highlighted,
  sometimes expanded into its subtopics. Works when sections are few and truly
  sequential; repeated too often it pads.
- **Section tabs:** a small row of section names at the top, current one marked,
  carries location without a separate page.
- **Question tracker:** an early page numbers the key questions, and later titles
  carry the number as a badge. Useful when a report answers fixed questions.
- **Progressive chips:** a statement repeats with its three challenge chips, each
  lit in turn before its evidence. Good for live talks with a countable structure.
  In our own application test, the lit chip row also worked as a strip at the top
  of each proof page, saving one page per item; not yet tested with an audience.
- **Paged counters:** `(1/3)` in the title when one table cannot fit one page; the
  frame and header row stay identical.
- **Question pages:** one to three sparse questions sit between dense evidence
  pages, resetting attention in a long review or course.
- **Marked appendix:** dividers, an appendix prefix, or a "backup" tag after the
  closing page separate the argument from lookup material.

## 4. Reuse a scaffold when items are peers

The most transferable mechanism was one layout repeated for items meant to be
compared: competitors, customer segments, markets or benchmark companies. Readers
learn the frame once and then see differences. Keep rows, order and field names
fixed, and write an explicit "not disclosed" or dash for gaps. Do not stretch this
to items that are not peers, since sameness then implies a false equivalence.

Recurring page patterns, each with its condition and cost:

| Pattern | Structure | Fits | Watch |
|---|---|---|---|
| Row-spine plan | Fixed left row labels, target band on top, columns per segment, quantified row at the foot | Planning across similar units | Five columns forced very small text; better as a pre-read |
| Peer scorecard | One column or card per peer, same fields, own side set apart, basis footnote | Fast competitive read | Mixed sources and dates need notes |
| Case triad | Capabilities, scene or product image, then 2-4 result numbers | Customer proof | The observed figures had no baseline or period |
| Layered stack | Horizontal layers, from foundation up to applications | Explaining a platform or architecture | Lists components; the title had to carry the argument |
| Radial landscape | Concentric arcs from core capability out to scenarios | Showing breadth at a glance | Labels become texture; poor for exact lookup |
| Goal tree | Target at the top, labeled levels of drivers and indicators | Decomposing a number into work | Fixed levels only help if they are comparable |
| Heat table with trend | Units as rows, periods as columns, shading for size, small trend line, one summary sentence | Many units over time | The observed shading had no legend; add one and state the threshold |
| Quadrant chart | Two metrics, labeled units, meaning written beside each group, an action line below | Sorting units into actions | Labels collided in crowded corners; axes must be defined |
| Annotated curve | One time series with events, phases or policy marks placed on it | Explaining why a trend moved | Annotation must not imply unproven cause |
| Number rail | Line or curve in the main area, a column of key figures at the side | Big-picture context with precise support | Each figure needs a source note |
| Self-assessment grid | Evaluation criteria as cells, each with a rating word and the requirement | Reviews against stated criteria | Cells held ratings, not evidence; put the proof on other pages or the ratings read as boasting |
| Two-state reveal | The same page returns with an added recommendation | Challenge to response in order | The observed second state rendered mostly empty; whether it was a build is unknown |

## 5. Assign emphasis a job

- Several decks used one main hue plus neutrals, with red kept for priorities,
  changed units or key clauses. Readers can then scan for what stands out. That
  this made them stronger is an inference.
- A large two-color template kit kept focus, base and context roles across many
  diagram types. A rainbow infographic kit used hue only to separate items, so
  color carried no meaning. Replace kit colors with roles before using a kit.
- Dense consulting-style pages marked a sentence-level skim path in the body with
  color and weight, which lets one page serve both a fast and a careful reader.
- Check and cross icons and priority stars worked where row text stated what each
  mark judged. Icons alone cannot hold a claim.

## 6. Make evidence checkable in proportion to the claim

- Research and roadshow pages carried source and note lines; review decks mostly
  did not. The saved script counts matching text shapes, not distinct pages, so
  source-page percentages remain unestablished.
- A research deck stated up front that its figures were external and partly the
  team's inference; another marked single statements "(inference)" inline. A
  one-line scope note protects both the claim and the speaker.
- Effective charts sorted categories, placed the takeaway on the chart, and used
  markers to tie a legend to a position. Do not reproduce an original chart's data
  or claims when transferring its form.
- One deck masked its values with placeholders on the page. Check that a mask is
  applied to the file itself, and that notes, hidden slides and embedded chart
  data do not retain the value; this pass did not check the file.

## 7. Treat long decks as a modular library

One organization's 146-page master and 27-page short version shared whole pages
in the same order. The short version dropped the agenda recaps and dividers; the
master kept them because its length needs them. A related deck repeated
"solution page, then one or two case pages" for each sector. The reusable unit is
the page with its scaffold, not the whole storyline: choose and reorder for each
audience, then rewrite the opening and close. Reused pages can point at pages the
subset dropped: in our own application test, a question badge and the original
page numbers survived into a short version without their question list. Remove
or restate such references and renumber. Two versions from different years
carried the same headline figures on the same page, so recheck that dated figures
are still current, and that one customer's material can be shown to another.

## 8. Permit deliberate departures

Some of the most memorable moments broke the system with a clear reason:

- One multi-speaker meeting deck switched to a paper-collage style for a whole
  culture section, with its own cover, then returned to its standard system. The
  change marked a different kind of talk. Cost: production effort and a sharp
  style jump.
- A strategy talk used a "one more thing" page to reframe the next section as a
  new capability. It depends on delivery and may read as a gimmick in print.
- A dark full-bleed network page conveyed complexity, while a boxed summary on the
  same page carried the actual argument. The graph is atmosphere with a legend;
  the box is the claim.

Judge a departure by its intent and effect in context, as candidate design cases,
and compare with a plain alternative. See [type-and-creative.md](../method/type-and-creative.md).

## 9. Watch for these failure signs

These are risks seen in actual pages, not bans:

- A polished opening followed by pages of default numbered notes, suggesting that
  notes were pasted late. Audit finish across the whole sequence.
- Glass panels with pale text on a pale ground that add surface but no hierarchy.
  Remove the effect mentally and see whether the argument still reads.
- Logo walls offered as proof. They show breadth, not outcomes. A wall paired with
  a stated share and a source was more checkable.
- Text far below comfortable reading size on a page made for projection. Small
  text in an appendix lookup table is a different case.
- Template kits ship with sample sentences and labels. None was seen surviving in
  a finished deck in this pass; check for them before delivery anyway.
- Infographic kits whose labels collided when text wrapped. Font substitution may
  have contributed; test real text in the actual font.

## 10. Questions before using a lesson

These are drawn from sections 1-9; they are a method, not a source observation.

1. How will this deck be consumed, and by whom? Does that justify this density?
2. If only the titles are read, what does the audience learn? Is that intended?
3. Where is the reader at any moment, and can they find their way back?
4. Are these items true peers? If so, is their frame consistent?
5. What does each color mean, and would removing it lose information?
6. Can the most important number be traced to its source, date and scope?
7. Does the new content actually have this structure, or is it being forced in?
8. What was tried as a plain alternative, and why was this choice kept?

Render the result and check it on actual pages. A pattern from this file proves
nothing about the new deck until it has been tested with the new content.
