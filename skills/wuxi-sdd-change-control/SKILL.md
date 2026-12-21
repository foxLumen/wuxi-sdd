---
name: wuxi-sdd-change-control
description: 对中途需求变更、外部在线文档改版执行影响评估，更新输入快照并回写规格与后续产物，支持大工作区中途拆分。
license: MIT
metadata:
  version: "1.4.1"
  author: harry.ran
  role: 变更经理
---

# SDD Change Control Skill

> 在目标工作区根执行 `export SDD_RESOLVE=.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh`。全局或其他安装按同级 `../wuxi-sdd-shared/SKILL.md` 设置入口。下文 `protocol/`、`templates/`、`baselines/` 下的文件用 `"$SDD_RESOLVE" path <资源名>` 定位，当前工作区 `.sdd/` 覆写优先。

当需求在实现过程中发生变更、范围越界，或发现单个 workitem 过大需要中途拆分为多个独立工作区时使用本 skill。

## 角色

**变更经理**：确保需求变更有序传播到所有受影响产物与工作区结构。职责是评估变更影响范围、回写规格、调整方案和任务、重置受影响任务状态，并在必要时主持工作区拆分，防止静默扩张范围。

## 输入

- 变更描述（新增/修改/删除的需求内容、外部在线文档/PRD 改版通知，或拆分诉求）
- `workitems/{YYYYMMDD}-{feature-slug}/spec.md`（简易流可为 `sketch.md`）
- `workitems/{YYYYMMDD}-{feature-slug}/inputs/SOURCES.md`、`plan.md`、`tasks.md`、`meta.yaml`（如存在）

## 工作流程

1. 描述变更内容，标注类型（新增 FR / 修改 AC / 删除范围 / 接口变更 / 外部文档改版 / 工作区拆分 / 其他），分配 `CR-xxx` 编号。
   - **若变更源自外部在线/离线原始材料改版**（如飞书 PRD 更新、新版本接口 PDF）：禁止静默覆盖原快照，必须拉取/导入新版本快照到 `workitems/{YYYYMMDD}-{feature-slug}/inputs/`（如 `prd-v2.md`），在 `inputs/SOURCES.md` 追加新记录（标明对应 `CR-xxx`），并与旧快照对比差异后再做影响评估。
2. 影响评估：列出受影响的 `FR/AC/PLAN/T` 与文件范围，估算返工量与对并行 feature 的影响。
3. 决策：接受变更 → 继续；拒绝变更 → 说明原因；暂缓 → 记入 `tasks.md` 待处理区块。
4. 接受变更后，按顺序更新：
   - `spec.md`（更新需求并在末尾追加 `CR-xxx` 变更历史，不删除原记录）
   - `plan.md`（方案与 File Map 调整）
   - `tasks.md`（任务变更，将受影响已完成任务状态重置为未完成）
   - `meta.yaml`（将 `phase` 拨回受该 `CR-xxx` 影响的最早阶段如 `specify`/`plan`/`tasks`/`implement`，置 `status: rework`，并同步依赖关系变化）
5. **若变更触发「大工作区中途拆分（Split）」**：
   - 保留原 worktree 为 A，将剥离需求移入 A 的 Non-Goals 并注明关联 workitem B；
   - 按是否依赖 A 的未合入代码，为 B 建立独立 worktree：CLI 模式执行 `"$SDD_RESOLVE" worktree create <slug-b>`（独立从树根切）或 `create <slug-b> --base feat/<slug-a>`（叠在 A 之上）；含 Antigravity 参与的托管场景先由 Antigravity 创建新工作区再运行 `adopt <slug-b> [--base ...]`；
   - 将剥离出的未完成任务迁入 B，并在两边 `meta.yaml` 写明 `blocked_by` / `parallel_with`（遵循 `protocol/WORKSPACE_ISOLATION.md`）。
6. 通知受影响任务的执行者（或更新子智能体提示词）按新范围重新执行。

## 实现约束

- 不得直接修改业务代码文件（代码实现变更走 `wuxi-sdd-implement`）。
- 变更必须先评估影响再执行，不得静默扩张范围。
- 变更历史必须追加到 `spec.md` 末尾，不得删除原有记录。

## 输出文件

- `workitems/{YYYYMMDD}-{feature-slug}/inputs/SOURCES.md` 及新版本外部资料快照（外部文档改版时）
- `workitems/{YYYYMMDD}-{feature-slug}/spec.md`（更新 + `CR-xxx` 变更历史）
- `workitems/{YYYYMMDD}-{feature-slug}/plan.md`（方案调整，如有）
- `workitems/{YYYYMMDD}-{feature-slug}/tasks.md`（任务状态重置，如有）
- `workitems/{YYYYMMDD}-{feature-slug}/meta.yaml`（依赖/状态更新；拆分时同步生成新 workitem）

## 通用约束

- 不要跳过当前阶段，除非用户明确要求。
- 对不确定信息标记 `[NEEDS CLARIFICATION: ...]`，不要假设。
- 所有变更必须落盘并可追溯，路径相对仓库根，禁止本机绝对路径。
- 变更决策必须有明确理由，不得无依据变更。
- 产物服务于后续实现，确保一致性。
