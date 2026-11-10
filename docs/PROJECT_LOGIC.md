# Hola-Design project logic

Observed: 2026-11-10. This describes the current working tree's responsibilities,
files and workflows. Arrows represent logical flow, artifacts or explicitly
marked synchronization. A consuming agent executes the Skill instructions.

The main chain is **task routing -> scene work -> traceable knowledge / actual
output -> revision-bound review -> feedback from a new task**. Source skills hold
methods; generated consumer skills hold conditional knowledge for a reference.

## 1. System logic

```mermaid
flowchart TB
    IN["User input<br/>Intent · content / references · delivery constraints"]
    ROUTE["design-distill<br/>Select scenes by task and future use"]
    IN --> ROUTE
    subgraph SCENES["Four scene skills · composable and independently installable"]
        PPT["PPT<br/>Narrative · page roles · native delivery"]
        UI["UI<br/>Visual expression + interaction / UX"]
        WEB["Web<br/>Page purpose · reading / action paths"]
        MOTION["Motion<br/>Interactive animation + linear sequences"]
    end
    ROUTE --> PPT & UI & WEB & MOTION
    UI -. "Optional composition: host state and temporal expression" .-> MOTION
    SHARED["shared/ · canonical maintenance source<br/>Methods · evidence · LOOP · common tools"]
    SYNC["sync_shared.py + shared-manifest.json<br/>Synchronize scene-local copies"]
    LOCAL["Bundled local methods and tools<br/>Each scene adds domain.py, checklist and recipes"]
    SHARED --> SYNC
    SYNC -. "Copy during maintenance / distribution" .-> LOCAL
    EXEC["Agent executes the selected scene and mode<br/>DISTILL · APPLY · REPAIR · MAINTAIN"]
    PPT & UI & WEB & MOTION --> EXEC
    LOCAL -. "Read / call local copies at runtime" .-> EXEC
    PROFILE["Traceable knowledge profile<br/>Sources · status · conditions · exceptions"]
    PACKAGE["profile_tools.py<br/>Structural validation and packaging"]
    CONSUMER["Testable consumer skill<br/>Conditional rules + local consumption tools"]
    NEW["New task / content<br/>Record applicability and actual outcome"]
    OUTPUT["Actual design / reconstruction<br/>Interface · website · deck · motion"]
    REVIEW["review.json + revision + finish<br/>Whole / detail / relations · behavior · integrity"]
    REPAIR["Attribute and repair<br/>Observation / rule / implementation / coverage"]
    DELIVERY["Deliver output and actual state<br/>Verified scope, version and remaining gaps"]
    MAINTAIN["Maintenance branch<br/>Diff, sync, functional and reference checks"]
    EXEC -->|Distill| PROFILE
    PROFILE --> PACKAGE --> CONSUMER --> NEW --> EXEC
    PROFILE -. "Rule review also binds to the journal" .-> REVIEW
    EXEC -->|Create / replicate| OUTPUT --> REVIEW --> DELIVERY
    REVIEW -->|Objection or gap| REPAIR --> EXEC
    EXEC -->|Maintain| MAINTAIN --> DELIVERY
```

- Clear scenes can enter their branch directly; the router is optional.
- `shared/` is a source-maintenance relationship. Installed scene and consumer
  skills use bundled copies, with no runtime import from the repository.
- UI, web and PPT can compose with motion. Product state, objects, focus and
  recovery stay with their host; motion owns the changing visual channels.
- Packaging creates a testable artifact. The current review governs acceptance;
  valid structure, successful export, frame metrics and design quality differ.
- The journal's `review_scope.task_kind` and delivery `capabilities` determine
  required loops and conditional checks. `loop_exit`/`stop` assess that task;
  `release_state` assesses three-loop knowledge acceptance. See the canonical
  [review contract](../shared/references/loop/review-closure.md).
- Consumers carry consumption/review tools. New source learning returns to the
  scene skill; consumers do not include the profile extractor/packager.

## 2. Task routes

```mermaid
flowchart LR
    ORIGINAL["Original creation<br/>Brief + actual content"] --> DESIGN["APPLY / DESIGN<br/>Implement and inspect actual output"]
    REPLICA["Replication<br/>Reference + fidelity scope"] --> RR["APPLY / REMIX<br/>Acquire -> reconstruct -> compare"]
    RR --> FIDELITY["Deliver reconstruction and fidelity scope<br/>Retain residuals and unknowns"]
    DISTILL["Distillation<br/>References + future use"] --> DR["DISTILL / REMIX<br/>Check the mechanism being learned"]
    DR --> RULES["Conditional rules<br/>Grade evidence and inference"]
    RULES --> DESIGN
    DESIGN --> REVIEW["Actual render / operation and review"]
    REVIEW -->|Full distillation or requested transfer| FEEDBACK["FEEDBACK<br/>New task, evaluator and actual result"]
    REVIEW -->|Current APPLY scope| EXIT["Run exit checks for the actual task and scope"]
    FEEDBACK --> EXIT
    FEEDBACK -. "Defect" .-> FIX["Return to the attributed layer<br/>Observation / rule / implementation / coverage"]
```

FEEDBACK here is a full-distillation requirement. Ordinary APPLY reviews its
current task without repeating historical corpus work. Replication addresses its
requested fidelity scope without automatically requiring unrelated new design.
Original creation does not need REMIX merely to use a motion tool. REPAIR resumes
and reopens existing records; MAINTAIN uses diff/functional checks without a
synthetic design LOOP PASS.

## 3. Responsibility and tool boundaries

| Layer | Responsibility and main files | Result |
| --- | --- | --- |
| Routing | `skills/design-distill/`; select task and scene scopes | One or more scenes with explicit boundaries |
| Scene methods | Four scenes' `SKILL.md`, `references/scene/`, `scripts/domain.py` | Domain records, extraction/design methods, conditional rules |
| Shared contracts | `shared/references/method/`, `records/`, `loop/` | Evidence grading, version binding, repair and exit |
| Shared tools | `profile_tools.py`, `loop_tools.py`, `review_coverage.py`, `kit.py` | Structure checks, consumers, snapshots and review results |
| Motion/capture tools | `record_window.py`, `inspect_recording.py`, `motion_tools.py`, pinned Reanimate | Permitted capture, decode, sampling, measurement and comparison |
| Engineering maintenance | `scripts/sync_shared.py`, `check_repository.py`, `tests/`, CI | Sync, provenance hashes, references and functional checks |
| Local task storage | `private/` and `temp/` | Private sources, task records, exports and disposable work |

Each scene owns its profile, checklist, recipes and consumer workflow. Shared
scripts use local scene configuration. Pinned third-party tools retain licenses
and source hashes; actual runtime/access availability remains environment-bound.
`inspect_recording.py` validates silent native recordings. Sound-bearing exports
need separate delivery checks; visual comparison does not establish audio sync.

## 4. Current fourteen-module composition

The local v14 bundle is an output instance, not another source scene in `skills/`.

```mermaid
flowchart TB
    LEGACY["Original v13 rules, specs, decisions and review<br/>Retain text, IDs, evidence grades and bytes"]
    MAP["v14 ownership and provenance mapping"]
    UV["Consumer UI · visual<br/>43 addressable clauses"]
    UIX["Consumer UI · interaction<br/>32 addressable clauses"]
    MR["Consumer Motion<br/>35 addressable clauses"]
    JOIN["composition.json<br/>Module IDs · clause IDs · host contracts"]
    RUNTIME["One fourteen-module native ESM runtime<br/>Retained in the UI consumer"]
    WORKBENCH["Composition workbench<br/>Order · select · read · act · confirm · undo"]
    STATE["One createUndoCollection<br/>One selectedId and object identity"]
    HISTORY["Historical r6 evidence<br/>Only identical runtime and specified paths"]
    LEGACY --> MAP --> UV & UIX & MR
    UV & UIX & MR --> JOIN --> RUNTIME --> WORKBENCH
    WORKBENCH <--> STATE
    HISTORY -. "Bridge by bytes and scope" .-> RUNTIME
```

Clauses come from existing record splits, detailed specs and the curve index.
The implementation stays composed while two consumers own distinct knowledge.
Classification does not create another message/order/Undo collection. Old review
records keep their old version. Source fidelity and independent transfer remain
UNVERIFIED for this instance.

## 5. Architectural observations

1. **Contracts are the main interfaces.** Skills guide execution, profiles describe
   knowledge and journals describe checks; bundled copies enable installation,
   while the consuming agent performs the work.
2. **Domain responsibility and runtime composition are different axes.** Motion
   crosses media; product task/state logic remains with its host scene.
3. **Maintenance and delivery are separate.** Canonical shared source supports
   consistency; local scene/consumer copies support independent use. Common tool
   additions require synchronization and package-level validation.
4. **Traceability adds version-management cost.** Profiles, implementation, captures,
   journals and manifests must match. Reorganization cannot renew old acceptance.
5. **Tool checks and design judgment remain distinct.** Scripts can reject missing
   proof or inconsistent files; quality, usability and transfer still need the
   corresponding actual observation and review.

## 6. Implementation basis

| Relationship | Current source |
| --- | --- |
| Five entry skills, four scenes and composition | [Router](../skills/design-distill/SKILL.md), [examples](../skills/design-distill/references/routing.md) |
| UI responsibility split | [Visual](../skills/ui-design-distill/references/scene/visual-design.md), [interaction](../skills/ui-design-distill/references/scene/interaction-design.md), [components](../skills/ui-design-distill/references/records/component-responsibilities.md) |
| Motion delivery branches | [Motion skill](../skills/motion-design-distill/SKILL.md), [delivery contract](../skills/motion-design-distill/references/records/motion-delivery.md) |
| Task routes, modes, loops and exit | [Execution](../shared/references/loop/execution.md), [revision binding](../shared/references/loop/review-closure.md) |
| Canonical source to local copies | [Sync](../scripts/sync_shared.py), [manifest](../scripts/shared-manifest.json) |
| Consumer package contents | [profile_tools.py](../shared/scripts/profile_tools.py), package flow |
| Engineering checks and local storage | [Repository check](../scripts/check_repository.py), [contribution rules](../CONTRIBUTING.md), [ignore rules](../.gitignore) |

The local example is located through its private task's `CURRENT-CONSUMERS.json`;
full private task evidence is not copied into public architecture documentation.
