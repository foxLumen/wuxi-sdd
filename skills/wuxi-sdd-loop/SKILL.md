---
name: wuxi-sdd-loop
description: >-
  SDD 开发-验证-修复端到端闭环：支持新需求（A1）与问题修复（A2）双入口，内置前置知识检索与输入固化，
  按设计取舍与风险矩阵编排实现、独立审查与分层验证（低风险简易流可草图内闭环，单轮通过直写 verify.md），
  通过三振止损与范围外隔离守住变更边界并按需触发 wuxi-sdd-wiki 收口。
  Use when 按 SDD 开发、需求交付闭环、问题修复闭环、异常排查、偶发问题复现、bug 修复验证、验证-测试-修复、spec 无异议开始实现、补 E2E。
disable-model-invocation: true
license: MIT
metadata:
  version: "1.8.2"
  author: harry.ran
  role: 交付闭环编排者
---

# SDD Loop Skill（开发-验证-修复闭环）

> 在目标工作区根执行 `export SDD_RESOLVE=.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh`。全局或其他安装按同级 `../wuxi-sdd-shared/SKILL.md` 设置入口。下文 `protocol/`、`templates/`、`baselines/` 下的文件用 `"$SDD_RESOLVE" path <资源名>` 定位，当前工作区 `.sdd/` 覆写优先。

**定位**：按 `protocol/SDD_PROTOCOL.md` 的 Routing & Risk Policy 分流。先核对「审查策略与兼容优先级」和项目配置，按阶段查适用章节。已核实的策略和有效证据在各阶段复用。

| 入口 | 典型场景 | Phase A 侧重 |
|---|---|---|
| **A1 新需求** | 新 feature、能力扩展、确定性改动 | 建 worktree + 按设计取舍与风险确定 `lane`/`risk_level` 与最小规划产物 |
| **A2 异常排查与修复** | 待确认现象、偶发异常、bug、回归、联调或验收失败 | 先留现场与复现条件，明确修复时补修复 AC（跨文件不强制补计划） |

## 角色与阶段委托

**交付闭环编排者**：串联各单点 SDD 技能（`constitution`、`orchestrator`、`sketch`/`specify`/`clarify-analyze`、`plan`/`tasks`、`change-control`、`implement`、`review`、`verify`、`wiki`），各阶段细则委托对应技能，不重复其全文。

## 输入

- 新需求描述 / 已有 workitem，或缺陷报告（现象、复现步骤、日志/截图、来源单号；外部问题分诊交接时入口固定为 **A2** 并沿用其验收环境）
- 项目工程宪章 `.sdd/constitution.md`、消费仓环境说明或项目配套环境技能（禁止跨项目套用命令）

**不启用**：纯问答、仅 code review、或符合 `protocol/SDD_PROTOCOL.md` L0 免建项微改且用户未要求闭环的零碎修改。

---

## 总流程

```text
A2 纯只读排查 → 仅在对话交接，结束。需要落盘或修复时从 Phase A 开始。
Phase A  工作区就位 + 前置知识检索/原料固化 + 梳理登记（确定 lane 与 risk_level，过范围门禁）
Phase B  实现 + 完整 diff 范围/风险复核 + 按风险矩阵与 review_policy 执行 wuxi-sdd-review
Phase C  复用证据，按需补测与修复。三振置 blocked 并停止
Phase D  核对验收与合并前提，获准合回后按需同步 Wiki
```

---

## 工作流程

### 先判断是否仅做 A2 纯只读排查

用户只要求了解现象或排查原因，无需写文件、改变环境或修复时，在 Phase A 前按以下方式处理。

- 只读现有材料和状态，按 `protocol/SDD_PROTOCOL.md`「异常现场与复现」在对话中区分反馈、实测和假设，交接脱敏现场、已试条件、结论边界与下一步。未复现不标记为已修复。
- 跳过工作区创建、接管和检查，不初始化或同步 Wiki，不固化 `inputs/`，不写工作项、不提交。不执行会改变现场的操作。在此结束，不进入 Phase A–D。
- 需要保存记录、更新已有工作项或修复时，从 Phase A 第 0 步开始。先确认工作区，再写入获准保存的材料。对话线索只作输入，正式验收需重新取证。

### Phase A：工作区就位与梳理登记

0. **工作区隔离（前置）**：按 `protocol/WORKSPACE_ISOLATION.md` 准备独立 worktree（CLI 用 `create`，Antigravity / 宿主托管场景先建区再 `adopt`），四元组写入 `meta.yaml`；已有 workitem 先执行 `"$SDD_RESOLVE" worktree check <slug>`；主检出纯文档/热修例外须已登记 `isolation_override`。
0.5. **前置知识检索与输入固化**：查询已有 Wiki，后续阶段复用。确定为标准或扩展流后才对缺失的 Wiki 轻量初始化。单次外部资料在当前工作项 `inputs/` 固化 `SOURCES.md` 和脱敏快照，后续只读，改版走 `wuxi-sdd-change-control`。

#### A1 · 新需求

1. 读 `.sdd/constitution.md`（如有），按 `protocol/SDD_PROTOCOL.md` 的设计取舍与事前六问确定 `lane` 和 `risk_level`（不按文件数或工期判档）：
   - **简易流（`sketch-implement`）**：委托 `wuxi-sdd-sketch` 产出 `meta.yaml` + `sketch.md`；
   - **标准流（`standard`）**：`wuxi-sdd-specify` → `wuxi-sdd-plan` → `wuxi-sdd-tasks`；
   - **扩展流（`extended`）**：标准流 + 专项设计 + `wuxi-sdd-analyze`。
2. 存在影响范围/风险/验收的 `[NEEDS CLARIFICATION]` / `[待确认]` 时列出并等待澄清。

#### A2 · 问题发现 / 修复

按 `protocol/SDD_PROTOCOL.md`「异常现场与复现」先留现场，在问题节定义待核实的问题和 TEST。仅要求落盘记录或排查时，保存已确认事实、未知项和下一步后结束，不进入 Phase B，不标记已修复。

1. **定位归属**：属已有 feature 优先更新原 workitem；否则新建 `workitems/{YYYYMMDD}-fix-{issue-slug}/`（沿用仓库既有命名）。
2. **按实际进度记录**（用 `templates/workitem/reproduction.md` 提取字段，不强求单建文件）：

| 文件 | 必写内容 |
|---|---|
| `spec.md` 或 `sketch.md` 问题节 | 首次现场、来源、影响、复现情况与待查线索；确定修复后补修复 AC 与原场景回归 TEST |
| `verify-log.md` | 实际执行后追加复现、对照与排除过程。用户转述不分配 EVID |
| `tasks.md` | 标准/扩展流列修复与回归任务；简易流直接写在 `sketch.md` |
| `verify-failures.md` | 来自验收失败或三振时更新对应 V-ID / 问题 ID |

3. **规划深度与风险**：按 `protocol/SDD_PROTOCOL.md` 判定 `lane` 与 `risk_level`——**跨文件修复不强制补写 `plan.md`**，仅在需要新设计取舍或协调多模块方案时升档补规划；变更契约、规则或扩大范围时同步关联文档并走 `wuxi-sdd-change-control`。

#### 门禁：范围无异议（满足全部才进入 Phase B）

- **A1**：对应 `lane` 的规划产物就绪且不违背宪章，无未解决 `[NEEDS CLARIFICATION]`。
- **A2 进入修复时**：问题可追溯，修复 AC、原场景回归与验证方法明确，影响修复范围的疑问已解决。
- **性能触发钩子（A1 / A2 均适用）**：性能优化、性能回退修复或量化收益必读 `protocol/PERFORMANCE.md`（按高风险处理，明确性能与正确性 AC、基线与对照方法，Phase B 改动前先测基线）。
- **共用**：工作区检查通过；非只读 Plan Mode，且用户明确无异议或已显式要求直接实施修复（低风险简易流无歧义且用户已显式要求闭环实施时，写完草图可直接推进，不重复停顿）。未过门禁停在 Phase A，**禁止写实现代码**。

---

### Phase B：实现、完整 diff 复核与按需审查

1. 委托 `wuxi-sdd-implement` 在目标 worktree 实施并执行适用检查。低风险简易流默认留在主对话。
2. **完整变更复核**：复用实现阶段对 `git diff <base_branch>...HEAD` 及暂存、未暂存、未跟踪内容的核对。越界先停，风险上升更新 `risk_level` 并按矩阵补审补验。
3. 按生效策略执行必要的 `wuxi-sdd-review`。全量审查（含旧键 `require_independent_review: true`）、高风险、扩展流或专项必审项须取得独立 `approve`。缺失时停止，不能靠自审放行。

---

### Phase C：验证 → 测试 → 修复（闭环）

**先复用证据**。符合协议「草图内验收」且所有 AC 和项目必检项已有有效通过记录时，跳过 C.0 至 C.2，直接核对文档和退出条件。其余情况仅补缺失或失效的检查。

#### C.0 环境预检

仅在待执行检查需要本地服务时，按仓库说明检查或启动验收栈，先跑 `"$SDD_RESOLVE" worktree status` 排查共享资源占用。**最终服务必须由当前 worktree 构建**；性能基线服务仅按 `protocol/PERFORMANCE.md` 隔离运行并核对来源。环境未就绪先记现场再处理。

#### C.1 分层验收顺序

性能优化类任务按 `protocol/PERFORMANCE.md` 在每次相关修复后重新对照与对账，Phase D 核对 `evidence/README.md`（或等价复盘）、逐轮数据与复算结果。

```text
L1/L2 单测与静态检查  →  按变更类型补验证矩阵证据（如接口断言 / L3 浏览器点验）  →  （L4 E2E 默认不自动新建）
```

- **L1/L2**：核对适用单测、组件测试与宪章启用的 lint、格式化和类型检查。实现阶段的有效结果直接计入。
- **L3**：涉及界面交互/端到端流程或接口联调时，按验证矩阵逐条核对 AC（浏览器点验委派 `browser` 只读子对话）；纯文案/后端局部改动不强迫起浏览器。
- **L4 E2E**：仅在用户明确要求、`tasks.md` 已有排期且 L3 已通、或 `spec.md` 明确要求交付时编写，不用新写 E2E 代替首次 L3 点验。

#### C.2 预期失败区分、修复循环与三振止损

- **区分预期失败与验收回归**：TDD 预期红灯、修复前复现、符合预期的拒绝或异常测试都不算验收失败。实现后验收失败或出现意外回归，保留现场并**当轮直接落 `verify-log.md`**，再进入最小 diff 修复与复测。
- **三振止损**：同一 AC / V-ID / 问题**连续 ≥ 3 轮**修复仍失败 → 记入 `verify-failures.md` 并置 `meta.yaml` 为 `status: blocked` → 停止自动修复上报重新定因（只读调查尝试不计入修复轮次）。
- **复测粒度**：修复后回到 Phase B 复核实际差异和风险。受影响的独立审查须补审。实现、依赖、测试条件或口径变化时仅重跑受影响检查并分配新 EVID。
- **范围外 / 历史问题隔离**：核实不影响当前验收后，在现有草图、报告或日志中登记 `ISS-xxx`，不夹带修复。

#### C.3 代码-文档一致性自检

按变更类型同步受影响的契约、业务规则、File Map 或环境文档（未触发则跳过；范围外不一致只登记）。

#### C.4 退出条件

三振、暂停或阻塞时记录原因并结束本轮，不进入 Phase D，不合并、不关单。全部 AC（含 A2 原场景回归）须具备有效证据，仅本次未复现不能判修复通过。正式验收有待签字项时仅可整理报告等待批准。

---

### Phase D：验证收口与合回

1. **验收**：草图内验收沿用已写回的 `sketch.md` 和 `meta.yaml`。其余委托 `wuxi-sdd-verify`，复用有效 EVID，首轮全绿直接写 `verify.md`。失败回到修复流程，`conditional_pass` 未签字时停止。
2. **合并前提**：按 `protocol/SDD_PROTOCOL.md` 核对最终变更、验收、必要的独立 `approve` 和合并授权。需上线时先走 `wuxi-sdd-release-review` 发布审批。任何一项未满足，保留工作区，禁止合并和关单。
3. **合回后收口**：按 `protocol/WORKSPACE_ISOLATION.md` 执行本地合回或确认 PR 已合入。本地交付在 `base_branch` 记录 `merged_into`，置 `phase: closeout, status: completed`。上线交付继续观察。按 `protocol/SDD_PROTOCOL.md` 的 Wiki 收口条件，仅在存在长期业务规则、全局映射、横切技术机制、配置、环境、可复用经验或产出性能复盘时同步 Wiki（重复执行保持幂等）。

---

## Commit 策略

- **触发原则**：用户显式启用闭环自动提交（直接调 `/wuxi-sdd-loop`、指令明确要求验证通过后自动提交，或项目宪章/交接契约授权）→ 范围内通过后立即 commit；否则整理清单与 commit message 待用户确认。
- **同轮合提**：简易流的 `sketch.md` 与 `meta.yaml` 随代码同提，走草图内验收时先写回结果。标准和扩展流同提 `tasks.md` 及变动的元数据。正式验收报告可与最终状态、审查及相关证据一起提交。合入前仅在 feature 分支提交，不提交失败态、密钥或临时产物。

## 质量门禁

- A2 纯只读排查在 Phase A 前结束，仅交付对话结论。进入 Phase A 后，未过工作区检查（`"$SDD_RESOLVE" worktree check`）且无 `isolation_override` → 停止。
- Phase A 范围门禁未过（无规划/问题登记、存在未决 `[NEEDS CLARIFICATION]`）→ 禁止写实现代码。
- 同一问题三振（≥ 3 轮未解决）→ 强制停损并记录 `verify-failures.md`。
- 严禁伪造验证结果或退出码；严禁夹带范围外修复。

## 输出文件与通用约束

A2 纯只读排查不生成文件。进入 Phase A 后，按实际路径与风险生成最小必需文件于当前 worktree 的 `workitems/{YYYYMMDD}-{slug}/`（草图内验收仅需 `meta.yaml` + `sketch.md`，其他产物按需生成，包括 `spec.md`、`plan.md`、`tasks.md`、`review.md`、`verify.md`、`verify-log.md`、`verify-failures.md`、`inputs/`、`evidence/`）。路径一律相对仓库根，禁止本机绝对路径与跨项目命令硬编码。
