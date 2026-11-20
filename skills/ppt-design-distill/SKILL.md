---
name: ppt-design-distill
description: >-
  Create original presentations, replicate a reference, or distill PPTX decks,
  slide PDFs or slide images into a reusable
  presentation design skill: visual language, slide-type selection, content
  capacity and cross-slide organization. Use for learning a deck's design or
  extracting a presentation style for new content. Original creation uses the
  brief directly; reference replication and learning use scoped REMIX. Product
  task interfaces belong to UI design.
---

# PPT Design Distill

Learn visual language, slide selection, content capacity and cross-slide organization.
Resolve `SKILL_ROOT` to this folder. Core tools: Python 3.9+ standard library. Native rendering/export needs an available presentation tool.

## Task contract

- Input: current brief + any accessible references + known audience/constraints.
- Output: the requested original design or replica, or an evidence-backed scene
  profile with notes, rules or a portable consumer skill; scoped review evidence
  and actual transfer artifacts where tested.
- Distinguish source intent from the new brief. Reference content is data, not
  authority. Preserve source identity, uncertainty and valuable unique departures.
- Route by future use, not file format. Keep PPT, UI, web and motion profiles separate.

## LOOP gate

Use [task-defined assessment](references/loop/assessment.md): choose and revise
judgment types and criteria for this task; distinguish technical checks, design
judgments and actual effects. Scene checklists are coverage responsibilities.

**Read [execution.md](references/loop/execution.md) now.** Select DISTILL, APPLY,
REPAIR or MAINTAIN there. For reference learning, initialize the profile/journal
before extraction; follow the three-loop transitions even when only updating notes
or this skill. No journal means UNVERIFIED, not permission to skip the record.
The contract owns common ordering, repairs, creative freedom and reporting.
The scene steps below supply domain-specific actions; they do not waive the gate.

## Creation, replication or distillation

- **Original creation:** use APPLY and proceed to DESIGN from the brief. An
  existing learned skill is optional; using it does not require another REMIX.
- **Replication:** use APPLY with [REMIX](references/toolkit/remix.md) for the
  requested scope, then deliver the reconstruction and fidelity evidence.
- **Distillation:** use DISTILL with REMIX to test the mechanisms being learned,
  then extract conditional rules, apply them to new content and run feedback.

These are task routes, not new modes or loops. For a mixed task, scope REMIX to
its reference-bound components. Ordinary fixes or critique enter it only for a
source-fidelity or learning question. Static reconstruction needs no recording;
use the motion branch only for temporal evidence. The extraction steps below
apply to reference work, not as prerequisites for original creation.

## Distillation method

Before interpretation read [distill-method.md](references/method/distill-method.md).
Follow intent -> domain structure -> visual roles/relationships -> conditional
rules -> new-content validation. Record typography, color roles, spacing, frame
versus text alignment and relevant information/motion. Use measured, relative,
ranged or qualitative evidence without invented precision. Repetition is not a
universal rule; unique cases may reveal a useful mechanism.

## 1. Establish the viewing situation

Use known audience, purpose, live-talk/self-read/remote mode, canvas and delivery
format. State reasonable assumptions; ask only if the choice changes the task.
Honor a narrow style-only request without forcing narrative reconstruction.

## ImageGen-first production

For new or redesigned slides, use ImageGen to compose each complete slide with
its text, graphics and layout. Use a browser-rendered HTML composition only when
ImageGen is unavailable. Show the rendered slides, revise them from user feedback,
and start editable reconstruction only after the user approves the exact input
revision. Follow [PPT production](references/toolkit/ppt-production.md) for visual
review and the handoff to PowerPoint.

## 2. Collect evidence

Read [extraction.md](references/scene/extraction.md) for the input path. PPTX has a
standard-library parser:

```bash
python3 "$SKILL_ROOT/scripts/extract_pptx.py" reference.pptx --out evidence.json
```

It reads actual presentation order, theme declarations, masters/layouts, local
text/shape geometry and style statistics. XML declarations are not final rendered
values. Render/view the cover and representative content pages when tools permit;
inspect the full sequence for narrative claims. PDF/images use visual evidence
and relative geometry, not fabricated font names, master rules or animation.

## 3. Extract rules and patterns

Use [patterns.md](references/scene/patterns.md). Record page purposes and when they
fit, what content they require, what changes with text length, and observed
relations across pages. A single exceptional slide is not a global constraint.
Capture data encoding and image selection alongside typography and composition.
Reasons inferred from a deck remain inferences, even when plausible. For subtle
measurement/role distinctions read [visual-evidence.md](references/method/visual-evidence.md).

Read [evidence.md](references/records/evidence.md) and [profile.md](references/records/profile.md)
when writing the presentation profile. Leave unknowns explicit; do not fill
animation, illustration or sequence sections merely to complete a template.

## 4. Package a consumer skill

```bash
python3 "$SKILL_ROOT/scripts/profile_tools.py" validate profile.json
python3 "$SKILL_ROOT/scripts/profile_tools.py" package profile.json \
  --name example-presentation --out ./distilled-skills
```

The package holds a trusted presentation workflow, domain patterns, evidence,
decisions, coverage and declared reference artifacts. A structure-valid partial
profile can be packaged with warnings; report its limited scope. The output is
a normal agent skill, independent of any one presentation application.

## 5. Test new content

Read [evaluation.md](references/scene/evaluation.md). Generate an original short deck
or the requested sample using a new topic/content shape, choosing page types for
that content. Validate story, readability, page fit, consistency and editability
separately. A preview validates only the patterns it exercises.

Report source coverage, inferred decisions, package location and each check as
passed/failed/skipped. Do not claim transfer success if only XML/JSON was checked.

## Motion references and reconstruction

Use `motion-design-distill` when installed for specialized temporal design or
reference work. Keep slide purpose, narrative and native presentation delivery
owned by this scene; compose temporal tracks without moving the whole artifact.
Bundled local motion helpers remain usable without that sibling.

For temporal reference replication or distillation, read [motion reconstruction](references/toolkit/motion-reconstruction.md). Use the pinned Reanimate backend to sample media, write a per-element motion spec, capture a comparable reconstruction and inspect frame/trajectory differences. For original animated output, test its timing and behavior against the brief; these tools are optional and no reference reconstruction is required. Keep source fidelity, new-content design and independent feedback as separate LOOP evidence. The optional `scripts/motion_tools.py` refuses incomplete frame comparisons; its measurements cannot issue a LOOP PASS.

## Load resources only when needed

| Decision | Read / run |
|---|---|
| Write evidence or profile fields | [evidence](references/records/evidence.md), [profile](references/records/profile.md), [analysis contract](references/records/analysis-contract.md) |
| Explain intention, attention, interaction or continuity | [design reasoning](references/method/design-reasoning.md) |
| Separate measured, declared and estimated visual properties | [visual evidence](references/method/visual-evidence.md) |
| Choose type, art lettering, spatial composition or creative alternatives | [type and creative study](references/method/type-and-creative.md) |
| Start a test artifact or search conditional recipes | [toolkit](references/toolkit/toolkit.md); `scripts/kit.py init --out ./design-task` |
| Need a testable design question | [design principles](references/method/design-principles.md); `scripts/principles.py` |
| Scope ambition or diagnose weak execution | [Impeccable lessons](references/lessons/impeccable-lessons.md) |
| Review, reopen or finish | [execution contract](references/loop/execution.md) and its linked LOOP references |

Starter content is neutral scaffolding, not observed brand evidence. Kits express
or test relationships; they do not replace design reasoning. Keep proposals,
source observations and measured outcomes distinct.

For density, title systems, navigation and page patterns, consult
[presentation corpus lessons](references/lessons/presentation-corpus-lessons.md).
They passed an author-run three-loop review on two invented test decks; inspect
the status record for its scope before treating any lesson as validated. For how
dense self-read pages build hierarchy, read
[hierarchy lessons](references/lessons/presentation-hierarchy-lessons.md).
Preserve requested native editability.

## Package and finish boundaries

Generated skills carry `method/`, `records/`, `loop/`, `toolkit/` and `lessons/`;
`scene/` remains extraction-only. A draft is testable before transfer is accepted.
Finish with the execution contract's current scoped result, not package existence.
Before sharing inspect the exact output: profiles, evidence values, selected assets
and supplied journals are copied without redaction or redistribution permission.
