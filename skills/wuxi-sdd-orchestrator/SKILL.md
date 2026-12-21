---
name: wuxi-sdd-orchestrator
description: 为多需求或重型子任务分配独立 git worktree + 分支，检测文件冲突，协调拆分、叠分支变基、合回与共享资源排期。
license: MIT
metadata:
  version: "1.4.2"
  author: harry.ran
  role: 项目经理
---

# SDD Orchestrator Skill

> 在目标工作区根执行 `export SDD_RESOLVE=.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh`。全局或其他安装按同级 `../wuxi-sdd-shared/SKILL.md` 设置入口。下文 `protocol/`、`templates/`、`baselines/` 下的文件用 `"$SDD_RESOLVE" path <资源名>` 定位，当前工作区 `.sdd/` 覆写优先。

当需要同时开发多个 feature、或单个复杂 feature 需拆分多子 worktree 并行、或需协调叠分支变基与合回顺序时使用本 skill。单 feature 落盘前也必须先建工作区（见「单 feature 快速路径」）。

## 角色

**项目经理**：管理多个并行 feature 与子工作区的隔离、拆分、变基、合回和冲突协调。职责是为每个 feature 分配**独立 git worktree + feature 分支**，建立依赖关系，检测源码文件冲突，标注共享资源（端口 / 容器 / 数据库）占用顺序。

## 输入

- 多个 feature 的 `workitems/{YYYYMMDD}-{feature-slug}/meta.yaml`
- 代码库文件结构
- 各 feature 的 `plan.md`（File Map，已生成时）
- `.sdd/worktree.conf`（基线分支、worktree 目录、需同步的本地文件）
- 协议：`protocol/WORKSPACE_ISOLATION.md`

## 工作流程

1. **盘点现状**：`"$SDD_RESOLVE" worktree status` → 已有 worktree、分支、脏文件、孤儿目录；未登记目录先核实归属并保留用户文件。`prune` 只用于清理失效的 Git 登记。
2. **分配工作区**（每个 feature 一次，遵循跨 Agent 兼容策略）：
   - **含 Antigravity 参与的多 Agent 协同**（如 Antigravity + Orca / Codex / Pi / DeepSeek 共享同一仓库）：**优先由 Antigravity 创建工作区**（因其不支持自定义根路径且无法读取外部自建目录，而其他 Agent 可通过 `git worktree list` 自动识别并共享 Antigravity 工作区），进入后运行 `"$SDD_RESOLVE" worktree adopt <slug> [--name "<显示名>"] [--base <branch>]`；
   - **非 Antigravity 场景**：既可由各宿主（Orca / Codex / Pi / DeepSeek / Cursor / Claude）建区后运行 `adopt <slug>`，也可按「切开 / 合回」执行 `"$SDD_RESOLVE" worktree create <slug> [--base <branch>] [--dir <自定义路径>]`；
   - 将输出的四元组 `base_branch` / `feature_branch` / `worktree_name` / `worktree`（仓库相对路径或 `@sibling/...` / `@home/...` / `@external/...`，`isolation_override: ""`）写入该 feature 的 `meta.yaml`；
   - 文档目录 `workitems/{YYYYMMDD}-{slug}/` 在**该 worktree 内**创建并随 feature 分支提交。
3. **建立 feature 依赖图**：
   - 有业务依赖（A 完成后 B 才能开始）→ `blocked_by`
   - 完全独立可并行 → `parallel_with`
4. **文件冲突检测**（`plan.md` 已生成时执行）：
   - 提取各 feature `plan.md` 的 File Map，检查目标文件交集
   - 输出冲突报告和解决策略（串行 / 拆分职责 / 先合入者优先，后者 `rebase`）
5. **共享资源排期**：worktree 只隔离文件系统，不隔离端口、容器、数据库。列出每个 feature 验证时需要的本地栈，标注独占资源及排期。
6. **更新各 feature `meta.yaml`**：`parallel_with`、`blocked_by`、`shared_resources`。
7. **生成调度与合回顺序**：推荐执行顺序、并行分组、合并顺序（先合入底层与共享接口，上游合并后下游执行 `rebase --onto`）。

## 切开 / 拆分 / 变基 / 合回（提交树）

每个 workitem 是提交树上的一条边：**切开点 = 合回点 = `meta.yaml.base_branch`**。集成树根是 `.sdd/worktree.conf` 的 `SDD_BASE_BRANCH`（下文记为 `<root>`）。

```text
<root>                       ← 树根（默认 base；直接子节点合回这里）
 ├── feat/a                  ← base=<root>，合回 <root>
 │     ├── feat/a-p3         ← 子 worktree（重型并行 Story），合回 feat/a
 │     └── feat/b            ← --base feat/a，合回 feat/a（若 feat/a 已合入 <root>，先 rebase --onto <root>）
 └── feat/c                  ← 不传 --base，合回 <root>
```

| 场景 | 操作命令 | 合回与清理 |
|---|---|---|
| 独立新 feature（CLI / 宿主托管） | `create <slug> [--dir <路径>]` 或宿主建区后 `adopt <slug>` | `merge <slug> [--rebase] [--strategy merge\|ff\|squash] [--remove-external]` |
| 叠在未合入分支之上 / 单 feature 拆子 Story worktree | `create <slug> --base <parent-branch>` | 先 `merge` 回 `<parent-branch>`，父分支再往上合 |
| 上游分支经修改/squash 合入 `<root>` 后更新下游 | `rebase <slug-child> --onto <root>`，再改 `meta.yaml.base_branch` | 重测后 `merge <slug-child>` |
| 远程 PR 已合入后清理本地 | 先同步本地基线并核对分支头 | `remove <slug> --delete-branch --merged`。Squash/Rebase 需另附 `--merged-head <已合入 PR 的原始完整提交号>`，无法确认则保留 |
| 大工作区中途拆分为 A + B | 协同 `wuxi-sdd-change-control` 剥离未完成任务，为 B `create` 新 worktree | 各自独立 verify & merge |

## 并行隔离口径（与 `wuxi-sdd-implement` 一致）

- **跨 feature**：绝对禁止两个 feature 共享检出目录。
- **单 feature 内部并行子智能体**：
  - 轻量无交集文件：可在同一 feature worktree 内并行，但**禁止子智能体修改 `tasks.md`/`meta.yaml` 与执行 `git` 写操作**，由主对话统一更新状态并提交；
  - 重型多 Story（需各自构建/单测/提交）：优先切子 worktree（`create <slug>-pN --base feat/<slug>`），彻底隔离工作树与构建缓存。

## 单 feature 快速路径

只有一个 feature 时不需要冲突检测，但**步骤 1、2 仍然必做**：无 worktree 不得进入 specify/implement。

## 冲突处理策略

| 冲突类型 | 建议策略 |
|---|---|
| 两个 feature 修改同一业务文件 | 串行执行，先完成优先级高的；后者在其 worktree 内 `"$SDD_RESOLVE" worktree rebase <slug>` |
| 一个修改接口，一个实现该接口 | 接口方先行合入基线，实现方 `rebase` 或基于接口分支 `--base` 叠作 |
| 共享工具类 / 配置文件 | 指定统一负责人，其他 feature 等待合入后 `rebase` |
| 只读引用，无写冲突 | 可并行，不需要处理 |
| 同时需要本地后端栈 / 同一端口 | 排期：一个 worktree 验证完停止，另一个再起；记录到 `verify.md`「共享资源占用」 |

## 质量门禁

- 每个 feature 必须有独立 git worktree + feature 分支，`meta.yaml` 四元组字段（`base_branch` / `feature_branch` / `worktree_name` / `worktree`）齐全；只有文档目录不算隔离。
- 跨 feature 严禁共享检出目录；同 feature 共享 worktree 并行时严禁子智能体并发改 `tasks.md` 或操作 `git`。
- 冲突必须显式记录并有解决策略，不得静默放行。
- `blocked_by` 中列出的 feature 完成前，被阻塞的 feature 不得进入 implement 阶段。
- 合入后核对基线与工作区状态。外部宿主管理、存在忽略文件或明确要求保留时，记录保留原因。未确认归属的目录不得自动删除。

## 输出文件

- 各 feature 的 `workitems/{YYYYMMDD}-{feature-slug}/meta.yaml`（更新 `base_branch` / `feature_branch` / `worktree_name` / `worktree` / `parallel_with` / `blocked_by` / `shared_resources`）
- `workitems/.conflict-log.md`（冲突报告 + 共享资源排期，多 feature 时生成）

## 通用约束

- 不要跳过当前阶段，除非用户明确要求。
- 对不确定信息标记 `[NEEDS CLARIFICATION: ...]`，不要假设。
- 输出必须落盘；路径一律相对仓库根，禁止本机绝对路径。
- 冲突决策与拆分/合回关系必须可追溯。
- 产物服务于后续实现与安全合回，避免空泛建议。
