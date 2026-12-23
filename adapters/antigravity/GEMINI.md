# Antigravity 平台适配指南（SDD）

本文件描述在 **Antigravity** 中运行 SDD 流程，以及与 **Orca / Codex / Pi / DeepSeek / Cursor / Claude Code** 跨 Agent 共享同一 Git 仓库工作区的操作规则。
**平台中立的协议约束见共享技能 `wuxi-sdd-shared/protocol/{SDD_PROTOCOL,WORKSPACE_ISOLATION,AGENT_ROUTING}.md`（若项目 `.sdd/` 存在覆写或 `--standalone` 副本则优先）。**

> 在目标工作区根目录使用 `export SDD_RESOLVE=.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh`。全局安装改用 `export SDD_RESOLVE="$HOME/.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh"`，独立安装用 `export SDD_RESOLVE=.sdd/scripts/sdd-resolve.sh`。其他安装使用当前加载的共享技能入口。用 `"$SDD_RESOLVE" path <资源名>` 定位协议和模板，按文件优先使用项目覆写。

## 激活方式

### 核心流触发词

| 触发词 | 进入阶段 |
|---|---|
| `SDD 草图` | `wuxi-sdd-sketch`（简易流/标准流/扩展流分流入口） |
| `SDD 写规格` | `wuxi-sdd-specify` |
| `SDD 写计划` | `wuxi-sdd-plan` |
| `SDD 拆任务` | `wuxi-sdd-tasks` |
| `SDD 实现任务 T-xxx` | `wuxi-sdd-implement` |
| `SDD 代码审查` | `wuxi-sdd-review` |
| `SDD 验证` | `wuxi-sdd-verify` |
| `SDD 闭环` | `wuxi-sdd-loop`（新需求 A1 / 问题修复 A2 端到端闭环） |
| `SDD Wiki / 同步文档 / 导入资料` | `wuxi-sdd-wiki`（`init` / `ingest` / `query` / `sync` / `lint`） |

### 治理层触发词（按需使用）

| 触发词 | 进入阶段 |
|---|---|
| `SDD 建工作区` | `wuxi-sdd-orchestrator` |
| `SDD 澄清` | `wuxi-sdd-clarify-analyze` |
| `SDD 宪章` | `wuxi-sdd-constitution` |
| `SDD 一致性分析` | `wuxi-sdd-analyze` |
| `SDD 发布审查 / 上线观察` | `wuxi-sdd-release-review` |
| `SDD 变更控制` | `wuxi-sdd-change-control` |

---

## 工作区隔离与跨 Agent 兼容（关键）

### 为什么 Antigravity 下不能先在主检出跑 `"$SDD_RESOLVE" worktree create <slug>`

1. Antigravity 目前**不支持自定义工作区根路径**，其项目侧边栏环境列表（`environments`）仅识别宿主自身创建在 `$HOME/.gemini/antigravity/worktrees/<repo>/<dir>` 下的托管工作区，无法读取仓库内 `.worktrees/<slug>` 或其他工具自建目录。
2. 若先在主检出用 `create <slug>` 建了 `.worktrees/<slug>` 并签出 `feat/<slug>`，不仅 Antigravity 读不到，还会因分支被占用导致 Antigravity 创建工作区报错。
3. 相反，**Orca / Codex / Pi / DeepSeek / Claude Code / Cursor** 均能通过标准 Git worktree 注册表（`git worktree list`）在同一项目下自动读取、展示并共享 Antigravity 创建的托管工作区。

### 标准操作流（四元组解耦）

1. **由 Antigravity 宿主建工作区**：在单目录项目下点击 `New Worktree` 或 `Fork in New Git Worktree`（注意：多目录会话不支持 Fork 到新 Worktree）。
2. **在新建工作区内执行 `adopt` 纳管**：
   ```bash
   "$SDD_RESOLVE" worktree adopt <slug> [--name "<侧边栏工作区显示名>"] [--base <base_branch>]
   ```
   - 自动将宿主临时分支重命名/对齐为 `feat/<slug>`；
   - 自动同步 `SDD_WORKTREE_SYNC` 本地配置（外部目录自动使用 `copy` 模式）；
   - 输出厂商中立路径编码（`@home/.gemini/antigravity/worktrees/<repo>/<dir>`）与 `worktree_name`，写入 `meta.yaml` 且 `isolation_override` 保持 `""`（绝不写本机绝对路径或用户名）。
   - 若其他工作区已有改动，保留原工作区，在原处继续或先备份并核对所有改动。
3. **跨 Agent 协同**：Orca / Codex / Pi / DeepSeek 在同一仓库下直接读取该 Git worktree 目录开展接力，运行 `"$SDD_RESOLVE" worktree check` 均可通过 1:1 目录与分支校验。
4. **合回保护**：完成后运行 `"$SDD_RESOLVE" worktree merge <slug>` 合入 `base_branch`，脚本默认**保留** Antigravity 托管物理目录（防止删崩当前会话 CWD），随后用 `"$SDD_RESOLVE" worktree status` 核实分支头和本地改动，确认可清理时再在宿主内归档。

---

## Plan Mode 与 SDD 正交状态机对齐

- Antigravity 的 **Plan Mode** 对应 SDD 的规划阶段（`phase: sketch | specify | clarify | plan | tasks | analyze`）。
- 仅当当前 `phase` 达到 `status: completed` 时才推进到下一 `phase`；若处于 `draft` / `partial` / `awaiting_approval`，**严禁**自动进入 `phase: implement` 或修改业务代码（非 Plan Mode 下，低风险无歧义简易流且用户已显式要求实施时，草图达标可直接衔接实施，验收仍按 `SDD_PROTOCOL.md` 的风险矩阵与生效审查策略执行）。
- 扩展流（`lane: extended`）必须完成 `phase: analyze`（`analysis.md` 结论为 `Go` / `Conditional Go`）并获用户显式批准后，方可退出规划期进入 `wuxi-sdd-implement`。

---

## Agent 与模型路由（Antigravity `invoke_subagent`）

遵循 `wuxi-sdd-shared/protocol/AGENT_ROUTING.md` 与 `.sdd/agent-routing.yaml`：

- `research`：调用内置只读 `research` 子智能体摸底存量代码与调用链；
- `review`：调用新开上下文、只读约束的子智能体执行 `wuxi-sdd-review`（推荐异构强推理模型做交叉盲审）；
- `browser`：调用内置 `browser` 子智能体做 L3 页面点验与截图取证，严禁顺手改业务代码；
- `analysis` / `docs`：重活可派子对话起草，但业务拍板与 `[NEEDS CLARIFICATION]` 确认统一由主对话面向用户完成。

## 平台冲突处理

若本文件与 `wuxi-sdd-shared/protocol/SDD_PROTOCOL.md` 存在冲突，**以更严格的验证闸门为准**。
