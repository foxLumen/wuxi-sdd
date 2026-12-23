---
name: wuxi-sdd-implement
description: 按任务依赖图或简易流草图执行实现，遵循 AGENT_ROUTING 路由协议与完整 diff 风险复核，支持串行、单 worktree 轻量并行与多子 worktree 并行。
license: MIT
metadata:
  version: "1.7.1"
  author: harry.ran
  role: 软件工程师
---

# SDD Implement Skill

> 在目标工作区根执行 `export SDD_RESOLVE=.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh`。全局或其他安装按同级 `../wuxi-sdd-shared/SKILL.md` 设置入口。下文 `protocol/`、`templates/`、`baselines/` 下的文件用 `"$SDD_RESOLVE" path <资源名>` 定位，当前工作区 `.sdd/` 覆写优先。

当 `tasks.md`（标准/扩展流）或 `sketch.md`（简易流）已就绪，需要按计划执行代码实现与单元测试时使用本 skill。

## 角色与会话分工

低风险简易流默认由主对话完成，遵守项目显式路由。需要委派时查 `protocol/AGENT_ROUTING.md` 对应环节。

| 层 | 执行者 | 职责 |
|---|---|---|
| **调度层** | 主对话（Coordinator） | 读取上下文、检查依赖与冲突、组装最小任务包、审核产出、更新 `tasks.md`/`sketch.md`、向用户确认歧义并决定提交 |
| **实现层** | 编码子智能体（配 `agent: main` 或无子对话时由当前会话执行） | 在目标 worktree 内按 TDD 写测试与最小实现，运行单测/静态检查，返回结构化结果 |

> **升级规则**：同一任务连续失败 **≥ 2 轮**，或遇到跨模块架构/并发/状态机根因问题时，停止重试并回报主对话重新定因。

## 输入

- **标准流 / 扩展流**：`tasks.md`（必填）、`plan.md`、`spec.md`、`meta.yaml`
- **简易流**（`lane: sketch-implement`，不限文件数）：`sketch.md`（必填）、`meta.yaml`
- 项目存在 `.sdd/constitution.md`、`.sdd/agent-routing.yaml` 时读取生效条款。按 `protocol/SDD_PROTOCOL.md`「审查策略与兼容优先级」合并新旧键，沿用同一工作项已核实的策略。

## 前置门禁（所有模式共用，不可跳过）

开始首个任务前核对 `protocol/SDD_PROTOCOL.md` 的实施门禁。工作区规则见 `protocol/WORKSPACE_ISOLATION.md` 对应章节。

1. 运行 `"${SDD_RESOLVE:-.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh}" worktree check {feature-slug}`；退出码非 0 立即停止并报告期望 worktree（仅已登记 `isolation_override` 的主检出纯文档/热修例外可跳过）。
2. **规划态退出核验**：确认前置规划阶段已达 `completed`（扩展流须已完成 `analyze` 且非 `No-Go`、必需外部资料已固化快照），当前非只读 Plan Mode，且已获用户批准退出规划（`sketch-implement` + `risk_level: low` 无歧义且用户已显式要求实施时可直接衔接）。将 `meta.yaml` 推进为 `phase: implement`、`status: in_progress`。
3. 传给编码子智能体的任务包须写明目标 worktree 与 `SDD_RESOLVE` 设置。实现期间禁止 `git stash` / `git checkout` / `git switch` 或改主检出；同步基线用 `"$SDD_RESOLVE" worktree rebase {feature-slug}`。

## 专项触发钩子（仅命中时读细则）

- **异常排查与修复**：按 `protocol/SDD_PROTOCOL.md`「异常现场与复现」和 `templates/workitem/reproduction.md` 先留证再复现；修复后复跑原场景和相邻正常路径，复现与修复过程记入 `verify-log.md`。
- **性能优化 / 回退修复 / 量化收益**：必读 `protocol/PERFORMANCE.md`，改动热点前先采基线，逐轮实验追加至 `verify-log.md` 并关联脱敏附件。仅触及性能敏感路径时做常规前后测量。

## 执行模式

### 简易流模式（`lane: sketch-implement`）

1. 核对 `sketch.md` 的范围与预估改动文件清单（**不设文件数上限**）：在批准范围内增减文件只更新清单；超出批准范围先走 `wuxi-sdd-change-control`；仅当出现新的设计取舍时停下调整 `lane` 补规划。
2. 按变更类型执行针对性检查及项目必检项。行为变化按 TDD 先红后绿，纯文案可用一次内容比对覆盖所有目标。预期红灯或拒绝测试随当前证据记录，不单独建日志。
3. **完整变更复核（必做）**：按 `protocol/SDD_PROTOCOL.md` 核对 `git diff <base_branch>...HEAD` 及暂存、未暂存与未跟踪文件，复核范围与第 3–6 问风险：
   - 满足协议「草图内验收」时，将 `AC → TEST → EVID` 写回 `sketch.md` 并置 `phase: implement, status: completed`。Loop 直接复用，合并前核对「合并前提」。
   - 否则在实现与适用检查通过后置 `phase: implement, status: completed`，按生效策略转入必要的独立审查和正式验证。仅风险变化才更新 `risk_level`，不强制补设计文档。首次验收失败当轮记入 `verify-log.md`，修复后复核实际变更并正式复验。

### 模式一：串行顺序执行（标准 / 扩展流默认）

按 `tasks.md` 依赖图执行（Phase 1 Setup、Phase 2 Foundational 必须串行完成，Foundational 完结前不启动 User Story，Polish 在所有 Story 之后）：

1. 确认当前 `T-xxx` 的 `blocked_by` 依赖均已完成，由主对话组装最小任务包（目标 worktree、File Map 路径、关联 `AC` 与边界约束、栈基线与测试命令、TDD 要求）。
2. 派发编码子智能体按 TDD 先红后绿实现并运行针对性测试/静态检查，返回修改文件、真实命令与退出码、疑问或范围外发现。
3. 主对话审核产出（核对 File Map 范围与测试断言有效性）后更新 `tasks.md` 状态并按需提交；同步 `meta.yaml` 的 `status`（`in_progress` / `partial` / `paused` / `blocked`）。
4. 全部任务完成后执行**完整变更复核**（`git diff <base_branch>...HEAD` + 暂存/未暂存/未跟踪文件），确认无越界及风险变化后置 `phase: implement, status: completed`，按 `protocol/SDD_PROTOCOL.md` 风险矩阵与 `review_policy` 切入 `phase: review, status: pending` 或 `phase: verify, status: pending`。

### 模式二：并行子智能体执行（复杂 feature 推荐）

Phase 1 + Phase 2 完成后，各 User Story 文件集合无交集时可选（存在文件或构建锁冲突则退回串行）：

- **方式 A（单 worktree 轻量并行）**：严格限定只改各自 `subagent-prompts/phase-N.md` 声明的文件；**禁止子智能体修改 `tasks.md`/`meta.yaml` 或执行任何 `git` 写操作**，由主对话统一收口。
- **方式 B（多子 worktree 树形并行，推荐用于多独立 Story）**：基于 `feat/{feature-slug}` 切子 worktree（`"$SDD_RESOLVE" worktree create {slug}-p3 --base feat/{feature-slug}`），完成后用 `worktree merge` 逐个合回并全量回归。

## 实现约束

- 所有改动只落在 `meta.yaml.worktree`（或其子 worktree）；超出 `plan.md` File Map / `sketch.md` 范围先走 `wuxi-sdd-change-control`。
- 不得删除、跳过或弱化已有测试；不得擅自引入未批准依赖；范围外问题只记入 `tasks.md` 末尾「待处理」区块（简易流记在 `sketch.md`），不顺手修。
- 发现 `spec`/`plan`/`tasks` 有误时暂停说明，不静默绕过。若 `.sdd/constitution.md` 启用栈基线，每个任务后同步执行对应风格/格式化与单测。

## 质量门禁

- 第一条任务前 `"$SDD_RESOLVE" worktree check` 退出码 0（标准流记入 T-001）。
- 每个完成任务附真实执行的测试与检查结果；行为改动覆盖正常/边界/异常路径。
- 完成实现后必做完整变更范围与风险复核，再按 `protocol/SDD_PROTOCOL.md` 决定进入草图验收、`wuxi-sdd-review` 或 `wuxi-sdd-verify`。

## 阶段性 Commit 策略

**核心原则：SDD 文档随对应代码一起提交，禁止事后单独补孤立 `docs(sdd)` commit；未获自动 commit 授权时，提交前先征询确认（`wuxi-sdd-loop` 显式授权场景除外）。**

- **简易流**（替换占位符后执行）：`git add -- <代码与测试> workitems/<feature>/sketch.md workitems/<feature>/meta.yaml`。草图内验收先写结论，再随本轮改动一起提交。
- **标准 / 扩展流**：按任务或 Phase 合提代码、测试、`tasks.md` 和本轮更新的 `meta.yaml` 等规划产物。
- **审查/验证修复循环**：每次 fix 提交须同带 `tasks.md`（简易流带 `sketch.md`）及本轮变动的 `meta.yaml` → `fix(<scope>): T-xxx: 修复 <问题>`
- 禁止在主检出或基线分支直接提交 feature 改动。

## 输出与通用约束

- 输出：目标 worktree 内代码与测试变更、`tasks.md`（或简易流 `sketch.md`）状态与验证记录。
- 路径一律相对仓库根，禁止本机绝对路径与厂商模型硬编码；不确定信息标 `[NEEDS CLARIFICATION: ...]`。
