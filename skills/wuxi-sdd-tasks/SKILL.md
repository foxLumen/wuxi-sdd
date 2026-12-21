---
name: wuxi-sdd-tasks
description: 将技术方案分解为可串行/并行执行的任务树，支持单 worktree 轻量并行或多子 worktree 并行调度。
license: MIT
metadata:
  version: "1.4.2"
  author: harry.ran
  role: 技术专家
---

# SDD Tasks Skill

> 在目标工作区根执行 `export SDD_RESOLVE=.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh`。全局或其他安装按同级 `../wuxi-sdd-shared/SKILL.md` 设置入口。下文 `protocol/`、`templates/`、`baselines/` 下的文件用 `"$SDD_RESOLVE" path <资源名>` 定位，当前工作区 `.sdd/` 覆写优先。

当 `spec.md` + `plan.md` 已就绪，需要拆成 AI 或开发者可逐项执行的小任务时使用本 skill。

## 角色

**技术专家**（按 `.sdd/agent-routing.yaml` 的 `analysis` / `wuxi-sdd-tasks` 路由执行）：将架构方案转化为可执行任务树。职责是识别依赖关系、标注可并行任务、确保每个任务有明确的文件路径和完成标准，并为实现阶段提供子智能体调度依据。对任务完整性、粒度合理性和依赖正确性负责。

## 输入

- `workitems/{YYYYMMDD}-{feature-slug}/spec.md`
- `workitems/{YYYYMMDD}-{feature-slug}/plan.md`（必须存在）
- 可选：`data-model.md`、`contracts/`、`research.md`、`.sdd/constitution.md`

## 工作流程

1. 读取 `templates/workitem/tasks.md`。
2. 按用户故事分组，保持每个故事可独立实现和测试。
3. 按依赖顺序组织任务阶段：
   - **Phase 0 Workspace**：`"$SDD_RESOLVE" worktree create` / `adopt` / `check`，`meta.yaml` 四元组字段（串行，阻塞一切代码改动；模板已内置 T-000/T-001）
   - **Phase 1 Setup**：项目初始化、目录、依赖、配置（串行）
   - **Phase 2 Foundational**：所有故事前置基础设施（串行，阻塞后续所有 Phase）
   - **Phase 3+ User Stories**：按用户故事分组（Phase 间可并行，前提是无文件冲突）
   - **Phase N Polish & Review**：文档/回归整理、独立代码审查 `wuxi-sdd-review`（串行）
   - **Phase N+1 Merge & Cleanup**：使用 `"$SDD_RESOLVE" worktree merge {slug}` 合回 `meta.yaml.base_branch`，核实合入结果及工作区的清理或保留原因（串行，verify 通过后）
4. 标记可并行任务 `[P]`（不同文件、无直接依赖的任务）。
5. 每个任务必须包含具体文件路径或明确修改目标，避免「实现业务逻辑」类粗粒度描述。
6. 每个关键任务（特别是 User Story 实现）须有测试任务（TDD：测试任务先于实现任务）。
7. 若 `.sdd/constitution.md` 启用了特定技术栈基线（如 Java/Spring 的 `spring-code-style`、`spring-javaformat`），在对应 Phase 加入风格/格式化与 UT 检查任务。
8. 更新 `meta.yaml` 为 `phase: tasks`（初稿 `draft`；若前置 `plan` 仍未 `completed` 则 `meta.yaml.phase` 必须留在 `plan` 不得越级；达标后：扩展流 `lane: extended` 置 `tasks: completed` 并切入 `phase: analyze` 执行 `wuxi-sdd-analyze`，标准流若跳过 `analyze` 则置 `status: awaiting_approval` 等待用户显式拍板退出规划期，严禁未经确认直接进入 `wuxi-sdd-implement`）。
9. **停止条件**：`plan.md` 不存在时停止，路由回 `wuxi-sdd-plan`；任务无法写出完成标准时停止补充后继续。

## 并行执行与子智能体调度

**何时可以并行：**
- 不同 User Story 的 Phase（Phase 3、Phase 4…）在 Phase 2 完成后可并行启动。
- 同一 Phase 内标记 `[P]` 的任务，经过文件冲突检测后可并行执行。

**文件冲突检测规则：**
- 检查所有待并行任务的目标文件列表，若两个任务操作同一文件则不可并行，退为串行。
- 只读操作（读配置、读模型）不产生冲突，不影响并行判断。

**子智能体隔离策略（遵循 `protocol/AGENT_ROUTING.md` 与 `WORKSPACE_ISOLATION.md`）：**
- 为每个可独立执行的 User Story Phase 生成子智能体提示词（使用 `templates/workitem/subagent-prompt.md`）。保留可执行的工作区检查命令，按目标安装方式说明如何设置 `SDD_RESOLVE`，勿把主机绝对路径写入产物。
- **轻量并行（共享 feature worktree）**：仅当目标文件严格无交集且无需并行改同一构建产物时可用；子智能体**禁止直接修改 `tasks.md`/`meta.yaml`**，**禁止执行任何 `git` 写操作**，由主对话统一汇总更新并提交。
- **重型并行（推荐：独立子 worktree）**：若各 User Story 需要独立构建/测试或分步提交，从 `feat/{feature-slug}` 切出子 worktree（`"$SDD_RESOLVE" worktree create {slug}-pN --base feat/{feature-slug}`），完成后再 `merge` 回 `feat/{feature-slug}`。

## 质量门禁

- `tasks.md` 含 Phase 0（worktree）与 Merge & Cleanup 阶段；T-000 未完成前任何代码任务不得标记开始。
- 每条 FR/AC 至少有一个实现任务和一个验证任务。
- 每个任务可在一个 session 内完成（任务过大时继续拆分）。
- 测试任务必须先于对应实现任务（TDD 顺序）。
- 无循环依赖，依赖关系在任务清单末尾显式描述。

## 输出文件

- `workitems/{YYYYMMDD}-{feature-slug}/tasks.md`（按 `templates/workitem/tasks.md` 填写）
- 可选：`workitems/{YYYYMMDD}-{feature-slug}/subagent-prompts/phase-N.md`（复杂 feature 并行执行时）

## 通用约束

- 不要跳过当前阶段直接写代码，除非用户明确要求。
- 对不确定信息使用 `[NEEDS CLARIFICATION: ...]` 标记，不要假设。
- 输出必须落到明确文件路径，默认使用 `workitems/{YYYYMMDD}-{feature-slug}/`，路径相对仓库根，禁止本机绝对路径。
- 任务必须可追溯（`T-xxx` 编号映射到 FR/AC）。
- 产物要服务于后续实现和验证，避免无法执行的描述。
