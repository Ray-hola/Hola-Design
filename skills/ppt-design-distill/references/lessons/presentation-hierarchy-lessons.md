# Hierarchy on dense report pages

Read when one self-read page must carry a lot: a plan across units, a peer
comparison, a review with evidence. This complements the
[corpus lessons](presentation-corpus-lessons.md), which cover density by reading
situation, title systems and cross-page structure. Live-talk pages are out of
scope here: they stay sparse and need little internal hierarchy.

## Basis and limits

- 12 dense pages from 11 private decks (strategy plans, peer scorecards,
  consulting benchmarks, research, reviews, case appendices), plus two flat
  counterexamples. [Status record](presentation-hierarchy-status.json).
- Sizes are **declared** run values read from the PPTX files. Titles that inherit
  their size from a layout were not resolved, and table text inside some
  charts was not counted. Renders used substituted fonts, so wrapping and
  overflow may be worse than in the originals.
- Many pages share one organization's templates. The mechanisms below repeat
  across at least two different template families; the exact numbers do not
  transfer as rules.
- No reader test was run; claims about what readers notice first are inferences
  from position, size and colour.

## 1. Build a claim pyramid, then let the layout show it

The strongest pages had three levels of argument, each with its own visual level:

| Level | Carries | How it was marked |
|---|---|---|
| Page title | The page's one claim | Largest text, full width at the top |
| Block header | A sub-claim or the summary of its block | Numbered panel head, full-width target band, section bar or column head; bold, mid size, often on a tint |
| Body | Evidence: bullets, cells, figures | Smallest body size, regular weight |

A target band placed above all columns read as the summary of the columns.
Numbered panels each opened with their own short claim, not a topic word.
Test: read only the title and the block headers. They should give the argument
without the body.

## 2. Keep few size steps and make them clear

- The ten dense pages declared 2-6 explicit sizes; eight put most characters in
  12 pt body text (one used 11, one 14). Titles, where declared, were 20-28 pt.
- A mid level of about 14-16 pt, usually bold, held block heads, column heads
  and headline numbers. Notes and sources sat at about 8-10 pt.
- Inside one line, the figure was larger or bold and its qualifier smaller and
  regular, for example a target number followed by its growth rate in brackets.
- More steps did not mean more order: one of the two pages with six sizes was
  also the most crowded in the sample. Prefer three or four steps with visible gaps over many near-equal sizes.

## 3. Emphasize inside a level by colour and weight, not size

- Consulting and research pages kept key clauses at body size and marked them in
  the accent colour, often bold. This creates a skim path through the evidence
  without adding a level.
- Bullets opened with a bold lead-in label followed by a colon, so a column of
  bullets reads as a list of labels first.
- Two-level cells put a bold primary line over a smaller grey qualifier, adding
  detail without another row.
- Weight is only a signal while it is scarce. One scorecard declared nearly all
  its text bold; there, weight carried no level and size, fill and sign colour
  had to do the work.

## 4. Group by structure, with one or two devices

- **Label spine:** row labels in dark filled blocks down the left, column heads on
  a light tint across the top. Together they act as coordinates for every cell.
- **Rules instead of fills:** the consulting template separated rows with thin
  rules and a heavy left bar beside each row label, and kept fills for diagrams.
- **One structure hue plus one accent:** a blue or grey-blue for labels and fills,
  red or orange only for emphasis and changed items.
- A page that combined solid boxes, dashed boxes, vertical label blocks, arrows and
  a Venn diagram needed circled numbers to restore its reading order. When
  grouping devices compete, remove one before adding numbering.

## 5. Encode reading order in position

- Summary band above the parts; periods as chevrons running left to right.
- Numbered panels or circled numbers when the order is not spatial.
- Verdict last: a comparison table ended in a column of check and cross marks,
  so reading each row left to right ends at its judgment.
- Cross-column alignment: a page placed a three-step cycle, sample deliverables
  and three stage cards in columns aligned row by row, so each step lines up with
  its proof.
- Notes bottom left, source bottom right, both at the smallest size.

## 6. Respect capacity

Cells whose numbers wrapped mid-value, labels that overlapped figures, and field
labels that broke over two lines all appeared where columns were narrow or text
long. Font substitution contributed, but the page was already at its limit.
When this happens, cut words, widen the column or move detail to an appendix
before shrinking type below the body size.

In our own application test, building the label spine and the cells as one grid,
so each row takes the height of its longest cell, let a doubled cell grow its row
instead of overflowing, while the labels stayed aligned. Fixed row heights would
have needed every cell trimmed to the shortest budget.

## 7. Know when flat is right

A summary table with one text level, a header row and alternating fills was easy
to scan but stated no conclusion, under a topic title. That suits a lookup page or
an appendix. A page meant to persuade needs at least the claim pyramid of
section 1.

## 8. Set a density target before building

Hierarchy is how a dense page stays readable; it is not a reason to leave space.
On the ten dense pages, declared text ran 442-1,081 characters (median about
714), and content ran from about 12-16% to 93-100% of the page height.

In our own application test, a page that followed sections 1-7 but held one
phrase per cell carried about 300 characters and left its lower third empty. The
user judged it too sparse, and the review had no density criterion to catch it.
The redo reached about 940 characters and 90% of the height by adding
substance, not filler: numbered causes with their evidence, status tags on
measures, owners and dates on next steps, a monthly mini-chart row, spent versus
pending money, and a definitions box.

- Put the target in the brief: characters and share of height used, taken from
  comparable references. Check both on the render. The character counts come
  from Chinese pages and do not carry over to other scripts: an English test page
  at about 430 words still filled only about 78% of the height, and reached 91%
  at about 470 words only after two rows of real data were added. For other
  scripts, lead with the height target and calibrate words on a reference.
- Build density inside cells: numbered items, inline sub-tables, status tags,
  small charts. One phrase per cell caps the page whatever the layout.
- Keep spacing tight: at 1280 px wide, about 4-10 px cell padding and a line
  height near 1.35-1.4, with body text still at 11-12 pt.
- Empty space on a self-read page is a finding to explain, not a retained
  tradeoff by default.

## Checks before delivery

1. Do the title and block headers alone give the argument?
2. How many size steps are there, and can each be told apart at a glance?
3. Is weight scarce enough to mean something?
4. What are the one or two grouping devices, and does anything compete with them?
5. Where does the eye start, and where does each row or block end?
6. Does any cell wrap a number, overlap a neighbour or break a label?
7. Does the page meet its density target with substance rather than filler?
