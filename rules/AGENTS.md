# SDD 工程护栏（跨 Agent 通用）

1. **跨 Agent 工作区隔离与兼容性**：
   - **含 Antigravity 参与的项目**：由于 Antigravity 不支持自定义工作区根路径且无法读取外部自建目录，而 Orca / Codex / Pi / DeepSeek 等均可通过 `git worktree list` 在同一项目下自动读取、展示并协作操作任意已注册的 Git worktree——**严禁**先在主检出执行 `sdd-worktree.sh create <slug>` 抢占分支。应先由 Antigravity 创建工作区，进入后运行 `.sdd/scripts/sdd-worktree.sh adopt <slug> [--name "<显示名>"]` 纳管，其他 Agent 直接共享该 Git worktree 协同。
   - **非 Antigravity 场景**：各 Agent 原生建区后跑 `adopt <slug>`，或用 `sdd-worktree.sh create <slug> [--dir <自定义路径>]`。
   - **四元组与厂商中立路径**：`feature_id`、`feature_branch`、`worktree_name`（UI 显示名）与 `worktree`（仓库相对路径 / `@sibling/...` / `@home/...` / `@external/...`）解耦；独立 worktree 下 `isolation_override` 保持 `""`（仅破例在主检出改纯文档/热修时填写）。
   - **外部宿主保护**：所有外部托管工作区（Antigravity / Orca / Codex / Pi / DeepSeek）在 `merge` 时默认不强制删除物理目录，由宿主负责归档清理，避免破坏活动会话句柄。

2. **正交 `phase × status` 双层状态机与规划态防越界门禁**：
   - `phase`（`sketch|specify|clarify|plan|tasks|analyze|implement|review|verify|release|observe|closeout`）只表达当前所处阶段；`status`（`pending|draft|in_progress|partial|paused|blocked|awaiting_approval|rework|completed`）只表达当前阶段内部生命周期。
   - 仅当当前 `phase` 达 `status: completed` 时才准推进至下一 `phase`；批量预起草多份规划文档时，`phase` 必须停留在首个未达 `completed` 的阶段。
   - 满足以下任一条件时，**禁止**修改业务代码或切入 `phase: implement`：
     - 宿主当前处于 Plan Mode；
     - `lane: extended` 未完成 `phase: analyze` 且结论非 `Go`/`Conditional Go`；
     - 本期必需外部参考在 `docs/raw/` 或 `inputs/` 仍为裸 URL 未固化快照；
     - 用户尚未在 `awaiting_approval` 显式拍板放行。

3. **路径、凭据与零遥测卫生**：
   - 仓库内所有文档、配置与验证日志严禁写入本机绝对路径、个人用户名、明文密钥或外部会话 UUID。
   - 本地 CLI、框架与设计/构建工具一律显式禁用远程遥测与未经批准的自动出站 Hook（默认启用 `DO_NOT_TRACK=1` 及对应工具的零遥测配置，如 `ASTRO_TELEMETRY_DISABLED=1`、`NEXT_TELEMETRY_DISABLED=1`、`IMPECCABLE_NO_TELEMETRY=1`、`IMPECCABLE_OFFLINE=1` 或项目级 `"telemetry": false`）。
