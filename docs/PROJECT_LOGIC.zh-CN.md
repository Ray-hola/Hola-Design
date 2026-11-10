# Hola-Design 项目逻辑图

观察日期：2026-11-10。本文描述当前工作区已经实现的职责、文件和工作流。
图中的箭头表示逻辑流、产物关系或注明的同步关系；Skill 指令由使用它的代理执行。

项目可以理解为：**任务路由 → 场景设计与学习 → 可追溯知识／实际产物 → 版本绑定审阅 → 新任务反馈**。
`skills/` 保存生产知识与设计产物的方法；生成的 consumer Skill 保存某个参考体系的条件化知识。

## 1. 项目总逻辑图

```mermaid
flowchart TB
    IN["用户输入<br/>任务意图 · 内容／参考 · 交付约束"]
    ROUTE["design-distill<br/>按任务与未来用途选择场景"]
    IN --> ROUTE

    subgraph SCENES["四个场景 Skill · 可组合、可独立安装"]
        PPT["PPT<br/>叙事 · 页型 · 原生交付"]
        UI["UI<br/>视觉表达 ＋ 交互／UX"]
        WEB["Web<br/>页面目的 · 阅读／行动路径"]
        MOTION["Motion<br/>交互式动效 ＋ 线性动态内容"]
    end
    ROUTE --> PPT & UI & WEB & MOTION
    UI -. "按需组合：宿主状态 ↔ 动态表达" .-> MOTION

    SHARED["shared/ · 唯一维护源<br/>方法 · 证据契约 · LOOP · 通用工具"]
    SYNC["sync_shared.py ＋ shared-manifest.json<br/>同步为场景内副本"]
    LOCAL["随场景分发的本地方法与工具<br/>各场景另有 domain.py、清单与配方"]
    SHARED --> SYNC
    SYNC -. "维护／分发时复制" .-> LOCAL

    EXEC["代理执行选定场景与模式<br/>DISTILL · APPLY · REPAIR · MAINTAIN"]
    PPT & UI & WEB & MOTION --> EXEC
    LOCAL -. "执行时读取／调用本地副本" .-> EXEC

    PROFILE["可追溯知识 profile<br/>来源 · 证据等级 · 条件 · 例外"]
    PACKAGE["profile_tools.py<br/>结构校验与打包"]
    CONSUMER["可测试的 consumer Skill<br/>条件化规则 ＋ 本地消费工具"]
    NEW["新任务／新内容<br/>记录规则适用性与实际结果"]
    OUTPUT["实际设计／复刻产物<br/>界面 · 网页 · 演示文稿 · 动态内容"]
    REVIEW["review.json ＋ revision ＋ finish<br/>整体／细节／关系 · 行为 · 完整性"]
    REPAIR["归因并修复<br/>观察方法／规则／实现／覆盖范围"]
    DELIVERY["交付产物与实际状态<br/>注明已验范围、版本与剩余缺口"]
    MAINTAIN["维护分支<br/>差异、同步、功能与引用检查"]

    EXEC -->|蒸馏| PROFILE
    PROFILE --> PACKAGE --> CONSUMER --> NEW --> EXEC
    PROFILE -. "规则审阅同样绑定 journal" .-> REVIEW
    EXEC -->|创作／复刻| OUTPUT --> REVIEW --> DELIVERY
    REVIEW -->|异议或缺口| REPAIR --> EXEC
    EXEC -->|维护| MAINTAIN --> DELIVERY
```

读图要点：

- 场景明确时可以直接进入相应 Skill，路由器按需使用。
- `shared/` 是源码维护关系。安装后的场景及 consumer Skill 使用包内副本；没有运行时回仓库导入 `shared/` 的要求。
- UI、Web、PPT 都能与 Motion 组合。UI 保留对象、任务状态、焦点与恢复；Motion 负责这些状态的动态表达。
- `package` 产生可测试的包，设计接受状态由当前审阅记录决定。有效结构、成功导出、逐帧指标与设计质量是不同结论。
- journal 的 `review_scope.task_kind` 和本次交付的 `capabilities` 决定必需 LOOP 与条件检查；`loop_exit`／`stop` 评价本次任务，`release_state` 评价三环知识验收。详见唯一维护的[审阅契约](../shared/references/loop/review-closure.md)。
- consumer Skill 携带消费与审阅工具，新的来源学习回到相应场景 Skill；它不携带 profile 提取／打包器。

## 2. 三类任务如何进入工作流

```mermaid
flowchart LR
    ORIGINAL["从零创作<br/>brief ＋ 真实内容"] --> DESIGN["APPLY / DESIGN<br/>实现并检查实际产物"]
    REPLICA["复刻<br/>具体参考 ＋ 保真范围"] --> RR["APPLY / REMIX<br/>采集 → 重建 → 比较"]
    RR --> FIDELITY["交付复刻与保真范围<br/>保留残差和未验内容"]
    DISTILL["蒸馏<br/>参考 ＋ 未来用途"] --> DR["DISTILL / REMIX<br/>检查被学习的机制"]
    DR --> RULES["形成条件化规则<br/>来源与推断分级"]
    RULES --> DESIGN
    DESIGN --> REVIEW["实际渲染／操作与审阅"]
    REVIEW -->|完整蒸馏或任务要求迁移| FEEDBACK["FEEDBACK<br/>新任务、评估者与实际结果"]
    REVIEW -->|当前 APPLY 范围| EXIT["按原任务及范围运行准出检查"]
    FEEDBACK --> EXIT
    FEEDBACK -. "发现缺陷" .-> FIX["按归因返回对应层<br/>观察方法／规则／实现／覆盖"]
```

此图中的 FEEDBACK 是完整蒸馏的要求。普通 APPLY 按当前任务审阅，不强迫重做历史语料；
复刻只要求其指定保真工作，不自动扩张为新内容设计。原创无需为使用动效工具而先找参考做 REMIX。
REPAIR 复用并重开既有记录；MAINTAIN 使用差异和功能检查，不制造设计 LOOP PASS。

## 3. 领域职责与工具边界

| 层 | 职责与主要文件 | 对外结果 |
| --- | --- | --- |
| 入口与路由 | `skills/design-distill/`；决定任务与场景边界 | 选定一个或多个场景，保留各自范围 |
| 场景方法 | 四个场景的 `SKILL.md`、`references/scene/`、`scripts/domain.py` | 领域结构、提取／设计方法、条件化规则 |
| 共享契约 | `shared/references/method/`、`records/`、`loop/` | 证据分级、版本绑定、修复与准出规则 |
| 共享工具 | `profile_tools.py`、`loop_tools.py`、`review_coverage.py`、`kit.py` 等 | 结构检查、消费包、快照与审阅结果 |
| 动效与录制工具 | `record_window.py`、`inspect_recording.py`、`motion_tools.py`、固定版本 Reanimate | 许可范围内的采集、解码、抽帧、测量与比较 |
| 工程维护 | `scripts/sync_shared.py`、`check_repository.py`、`tests/`、CI | 同步、来源散列、引用与功能检查 |
| 本地任务资料 | `private/` 与 `temp/` | 私人来源、任务记录、导出与可丢弃工作文件 |

场景内有自己的 profile 结构、LOOP 清单、配方和 consumer 工作流；共享脚本通过本地场景配置工作。
第三方后端保留固定版本、许可证和来源散列；可用工具及源文件访问仍取决于实际环境和授权。
`inspect_recording.py` 针对静默原生窗口录屏，音轨成片另行检查；视觉比较不证明音画同步。

## 4. 当前 14 模块实例的组合逻辑

以下是本地 v14 知识包的实例，属于产物层，不是 `skills/` 下第五个场景。

```mermaid
flowchart TB
    LEGACY["原 v13 规则、规格、决策与验收<br/>保留原文、ID、证据等级及字节"]
    MAP["v14 职责与溯源映射"]
    UV["consumer UI · 视觉<br/>43 条可定位条款"]
    UIX["consumer UI · 交互<br/>32 条可定位条款"]
    MR["consumer Motion<br/>35 条可定位条款"]
    JOIN["composition.json<br/>模块 ID · 条款 ID · 宿主约束"]
    RUNTIME["一套 14 模块原生 ESM 运行时<br/>仍由 UI 消费包保存"]
    WORKBENCH["组合工作台<br/>排序 · 选择 · 阅读 · 操作 · 确认 · 撤销"]
    STATE["同一 createUndoCollection<br/>同一 selectedId 与对象身份"]
    HISTORY["历史 r6 证据<br/>仅适用于相同运行时代码和已验路径"]
    LEGACY --> MAP --> UV & UIX & MR
    UV & UIX & MR --> JOIN --> RUNTIME --> WORKBENCH
    WORKBENCH <--> STATE
    HISTORY -. "按字节与范围衔接" .-> RUNTIME
```

这些条款来自旧记录的拆分、既有详细规格和曲线索引。代码保持组合，规则按职责分属两个 consumer Skill。
主工作台不因为规则分类而产生第二套消息、排序或撤销数据。旧验收记录继续指向旧版本；知识整理不扩大其范围。
该实例的原作完整保真与独立新任务迁移仍为 UNVERIFIED。

## 5. 架构师观察

1. **项目的主要接口是契约。** Skill 指令约束执行，profile 描述知识，journal 描述检查；文件副本承担可安装性，代理承担执行。
2. **领域边界按责任划分，组件按实际运行关系组合。** Motion 是跨媒介能力，UX 中的状态与任务逻辑仍由产品场景负责。
3. **维护面与交付面分离。** `shared/` 保证一致维护，场景包与 consumer 包保证独立使用；增加公共脚本时需要同步与包内验证。
4. **可追溯性是架构能力，也带来版本管理成本。** profile、实现、截图、journal 和 manifest 的版本必须匹配；更改文档归属不能刷新历史接受状态。
5. **工具检查与设计判断保持分工。** 脚本可以拒绝缺失证据或不一致文件，实际质量、可用性与迁移有效性仍需要对应的观察和审阅。

## 6. 依据

| 架构关系 | 当前实现依据 |
| --- | --- |
| 五个入口、四个场景及组合规则 | [路由 Skill](../skills/design-distill/SKILL.md) 与 [路由示例](../skills/design-distill/references/routing.md) |
| UI 视觉与交互职责 | [视觉](../skills/ui-design-distill/references/scene/visual-design.md)、[交互](../skills/ui-design-distill/references/scene/interaction-design.md)与[组件职责](../skills/ui-design-distill/references/records/component-responsibilities.md) |
| Motion 的两种交付 | [Motion Skill](../skills/motion-design-distill/SKILL.md)与[交付契约](../skills/motion-design-distill/references/records/motion-delivery.md) |
| 三类任务、四种模式、LOOP 与准出 | [执行契约](../shared/references/loop/execution.md) 与 [审阅版本绑定](../shared/references/loop/review-closure.md) |
| 共享源同步到场景副本 | [sync_shared.py](../scripts/sync_shared.py) 与 [同步 manifest](../scripts/shared-manifest.json) |
| 生成消费 Skill 的实际内容 | [profile_tools.py](../shared/scripts/profile_tools.py) 的 package 流程 |
| 工程检查与本地资料边界 | [仓库检查](../scripts/check_repository.py)、[贡献约定](../CONTRIBUTING.md)与[忽略规则](../.gitignore) |

本地实例通过私人任务目录中的 `CURRENT-CONSUMERS.json` 定位；完整任务证据不进入公共架构文档。
