---
name: wuxi-sdd-implement
description: 按任务依赖图或简易流草图执行实现，遵循 AGENT_ROUTING 路由协议，支持串行、单 worktree 轻量并行与多子 worktree 并行模式。
license: MIT
metadata:
  version: "1.5.1"
  author: harry.ran
  role: 软件工程师
---

# SDD Implement Skill

> 在目标工作区根执行 `export SDD_RESOLVE=.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh`。全局或其他安装按同级 `../wuxi-sdd-shared/SKILL.md` 设置入口。下文 `protocol/`、`templates/`、`baselines/` 下的文件用 `"$SDD_RESOLVE" path <资源名>` 定位，当前工作区 `.sdd/` 覆写优先。

当 `tasks.md`（标准/扩展流）或 `sketch.md`（简易流）已就绪，需要按计划执行代码实现与单元测试时使用本 skill。

## 角色与会话分工

遵循 `protocol/AGENT_ROUTING.md` 的调度与执行分工（具体子智能体与模型由消费仓库 `.sdd/agent-routing.yaml` 的 `coding` / `wuxi-sdd-implement` 配置或平台默认决定，不写死特定 IDE/模型名）：

| 层 | 执行者 | 职责 |
|---|---|---|
| **调度层** | 主对话（Coordinator） | 读取任务与上下文、检查依赖与冲突、组装最小上下文任务包、审核产出、汇总更新 `tasks.md`、与用户确认歧义并执行合并与提交决策 |
| **实现层** | 编码子智能体（`.sdd/agent-routing.yaml` 的 `coding` 路由；配 `agent: main` 或平台无子对话时由当前会话执行） | 在指定 worktree 内编写测试（TDD 先红后绿）、实现最小代码、运行单测/静态检查，返回结构化结果 |

> **升级规则**：编码子智能体对同一任务连续失败 **≥ 2 轮**，或遇到跨模块架构/并发/状态机根因问题时，必须停止重试并回报主对话重新定因，禁止低档模型死循环。

## 输入

- **标准流 / 扩展流**（`lane: standard | extended`）：
  - `workitems/{YYYYMMDD}-{feature-slug}/tasks.md`（必须存在）
  - `workitems/{YYYYMMDD}-{feature-slug}/plan.md`（范围边界和 File Map）
  - `workitems/{YYYYMMDD}-{feature-slug}/spec.md`（验收标准）
- **简易流**（`lane: sketch-implement`，改动文件 ≤ 3 / 原型）：
  - `workitems/{YYYYMMDD}-{feature-slug}/sketch.md`（必须存在，含 In Scope / Out of Scope）
  - `workitems/{YYYYMMDD}-{feature-slug}/meta.yaml`
- 可选：`.sdd/constitution.md`（工程宪章及启用的语言基线）、`.sdd/agent-routing.yaml`（子智能体路由映射）

## 前置门禁：工作区隔离与规划态退出（所有模式共用，不可跳过）

协议：`protocol/WORKSPACE_ISOLATION.md` 与 `protocol/SDD_PROTOCOL.md`。开始第一条任务前：

1. 运行 `"${SDD_RESOLVE:-.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh}" worktree check {feature-slug}`。
2. 退出码非 0（位于主检出 / 分支不匹配 / 当前目录与 `meta.yaml.worktree` 不一致）→ **停止实现**，报告当前目录与期望 worktree，提示 `create {feature-slug}` 或在宿主托管工作区内运行 `adopt {feature-slug}`；不得「先在这里改了再说」。
3. **规划态退出核验**：确认前置规划阶段已达 `status: completed`（扩展流 `lane: extended` 须已完成 `phase: analyze` 且 `analysis.md` 为 `Go`/`Conditional Go`、必需外部参考已固化快照非裸 URL），且用户已显式批准退出规划态（非只读 Plan Mode），随后将 `meta.yaml` 推进为 `phase: implement`、`status: in_progress`。
4. 传给编码子智能体的任务提示词必须写明**工作目录 = 该 worktree**（或对应子 worktree）；子智能体执行前先确认处于正确目录与分支。传递 `SDD_RESOLVE` 的设置方式，确保新会话在自己的工作区也能运行检查。
5. 实现期间禁止 `git stash` / `git checkout` / `git switch` / 修改主检出目录。需要同步基线更新时在本 worktree 内执行 `"$SDD_RESOLVE" worktree rebase {feature-slug}` 或 `git rebase {base_branch}`。
6. 例外仅限 `meta.yaml.isolation_override` 已登记的主检出纯流程/文档类 workitem（外部托管 worktree 走 `adopt` 与编码路径，不使用 `isolation_override`）。

## 执行模式

### 简易流模式（`lane: sketch-implement`）

当仅有 `sketch.md`（无 `plan.md`/`tasks.md`）时：
1. 核对 `sketch.md` 中的 In Scope / Out of Scope 与预估改动文件清单（必须 ≤ 3 个业务文件；若实施中发现超界或需改表/跨服务，停止并升级为标准流走 `wuxi-sdd-specify`）。
2. 按 TDD 编写或补齐针对性测试，再做最小实现，运行单测与宪章启用的 lint/格式化校验。
3. 将实际改动文件与验证结果回写到 `sketch.md` 末尾「实现与验证记录」节。

### 模式一：串行顺序执行（标准/扩展流默认）

按 `tasks.md` 依赖图逐一执行：

1. 读取 `tasks.md`，确认当前任务 ID（`T-xxx`）及 `blocked_by` 依赖均已完成。
2. 主对话分析任务上下文：读取相关文件、归纳实现要点与项目既有约定（遵循 `.sdd/constitution.md` 启用的基线与既有代码风格），组装给编码子智能体的**最小充分任务包**：
   - 工作目录（目标 worktree 相对路径）与分支
   - 目标文件路径（严格落在 File Map 内）和期望行为
   - `spec.md` / `plan.md` 中的相关 AC 与边界/异常约束
   - 项目启用的技术栈基线与测试命令
   - TDD 要求：先写失败测试，再写最小实现至通过
3. 派发编码子智能体（按 `.sdd/agent-routing.yaml` 的 `coding` / `wuxi-sdd-implement` 配置传 `agent`/`model`；未配置则按平台默认）：
   - 先写测试并确认失败（TDD 红灯）
   - 实现最小可用代码（TDD 绿灯）
   - 运行针对性单元测试与宪章启用的 lint/格式化检查
   - 返回：修改文件列表 + 实际命令与退出码 + 任何疑问或范围外发现
4. 主对话审核产出：核对是否在 File Map 范围内、测试断言是否有效、有无异常疑问；发现越界或 spec/plan 错误时暂停说明，不静默绕过。
5. 由**主对话**更新 `tasks.md` 中当前任务状态与验证摘要，按需提交。
6. 阶段内按实际进展同步 `meta.yaml`（活跃推进 `in_progress`、阶段性提交但仍有剩余任务 `partial`、跨会话交接挂起 `paused`、连续失败升级卡点 `blocked`）；全部任务完成后置 `phase: implement`、`status: completed`，并切入下一阶段（启用 `wuxi-sdd-review` 时置 `phase: review, status: pending`，否则置 `phase: verify, status: pending`）。

**Phase 串行规则：**
- Phase 1 Setup 和 Phase 2 Foundational 必须串行完成。
- Foundational 未完成前，不得启动任何 User Story Phase。
- Polish Phase 必须在所有 User Story Phase 完成后执行。

### 模式二：并行子智能体执行（复杂 feature 推荐）

当 Phase 1 + Phase 2 已完成后，且各 User Story Phase 的目标文件集合无交集，可选以下两种并行隔离方式之一：

- **方式 A（单 worktree 轻量并行，适合纯无交集文件且单测独立）**：
  - 所有编码子智能体共享当前 feature worktree，**严格限定**只改各自 `subagent-prompts/phase-N.md` 声明的文件集合；
  - **强制规则**：并行子智能体**禁止修改 `tasks.md`/`meta.yaml`**，**禁止执行任何 `git` 写操作（`add`/`commit`/`stash`/`checkout`/`switch`）**；状态更新与合并验证统一由主对话在全部子智能体返回后串行收口。
- **方式 B（多子 worktree 树形并行，推荐用于多独立 Story / 需各自编译与提交）**：
  - 基于当前 `feat/{feature-slug}` 切出子 worktree（`"$SDD_RESOLVE" worktree create {slug}-p3 --base feat/{feature-slug}`），各编码子智能体在独立目录内完整跑构建与 TDD，互不踩踏缓存与工作树；
  - 完成后用 `"$SDD_RESOLVE" worktree merge {slug}-p3` 逐个合回 `feat/{feature-slug}`，再由主对话跑全量回归。

**冲突降级**：若两个 Phase 操作同一文件或共享同一构建/测试锁，退为串行执行，不强行并行。

## 实现约束

- 所有改动只落在 `meta.yaml.worktree`（或其子 worktree）指向的目录；主检出目录对本 feature 只读。
- 只修改 `plan.md` 文件清单（或 `sketch.md` 范围）中列出的文件；超出范围先走 `wuxi-sdd-change-control`。
- 不得删除、跳过或弱化已有测试，除非说明原因并获得确认。
- 不得引入新依赖，除非 `plan.md` 明确允许或用户确认。
- 不得夹带范围外功能或顺手修历史问题，一律记录到 `tasks.md` 末尾「待处理」区块。
- 每个任务完成后由主对话更新任务状态并说明验证结果，不得批量敷衍勾选。
- 发现 spec/plan/tasks 有错误时暂停并说明，不要静默绕过。
- 若 `.sdd/constitution.md` 启用了特定技术栈基线（如 Java/Spring 的 `spring-code-style` 与 `spring-javaformat`），每个任务后同步执行对应风格/格式化校验与单测。

## 质量门禁

- 第一条任务开始前 `"$SDD_RESOLVE" worktree check` 退出码 0（结果记入 `tasks.md` T-001）。
- 每个完成任务附有真实执行的验证结果（测试、lint、格式化退出码）。
- 测试先行（TDD）：行为改动具备测试先失败再通过的证据，且覆盖正常/边界/异常路径。
- 实现范围与 `plan.md` 文件清单一致；全部实现完成后建议经过独立只读 `wuxi-sdd-review` 再进 `wuxi-sdd-verify`。

## 阶段性 Commit 策略

**核心原则：SDD 文档必须随对应代码一起提交，禁止事后单独补 `docs(sdd)` commit；未获用户授权自动 commit 时，每阶段提交前先征询确认（`wuxi-sdd-loop` 显式授权场景除外）。**

### 任务级 commit（简易流 / 任务数 ≤ 5）

```bash
git add <实现的代码与测试文件> workitems/<feature>/tasks.md   # 简易流为 sketch.md
git commit -m "feat(<scope>): T-xxx: <描述>"
```

### Phase 级 commit（标准流 / 扩展流）

每个 Phase 全部任务完成后汇总提交（含本 Phase 代码、测试、`tasks.md` 及实际变更的 `plan.md`/`spec.md`）：

```bash
git add <Phase 代码与测试文件> workitems/<feature>/tasks.md
git commit -m "feat(<scope>): Phase-N: <Phase 标题>"
```

### `wuxi-sdd-loop` 验证修复循环 commit

验证或 Review 阶段发现范围内缺陷并修复时，每次 fix 提交同样须带 SDD 文档：

```bash
git add <修复代码与测试文件> workitems/<feature>/tasks.md
git commit -m "fix(<scope>): T-xxx: 修复 <问题>（review/verify 阶段发现）"
```

**禁止：**
- 所有代码提交后再补一个孤立的 `docs(sdd): ...` commit 补入 spec/tasks/meta
- 在主检出目录或基线分支上直接提交 feature 改动

## 输出

- 代码与测试变更（落盘到目标 worktree）
- `workitems/{YYYYMMDD}-{feature-slug}/tasks.md`（或简易流 `sketch.md`）任务状态与验证摘要

## 通用约束

- 不要跳过当前阶段直接写代码，除非用户明确要求。
- 对不确定信息使用 `[NEEDS CLARIFICATION: ...]` 标记，不要假设。
- 输出必须落到明确文件路径，路径相对仓库根，禁止本机绝对路径与厂商模型硬编码。
- 任务完成状态必须可追溯（`T-xxx` + 实际验证结果）。
- 产物要服务于后续审查与验证，每个变更必须可回归测试。
