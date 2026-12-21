# Claude 平台适配指南（SDD）

本文件描述在 **Claude Code（推荐，完整本地工具）** 与 **Claude Projects / API（无本地工具降级模式）** 中运行 SDD 流程的操作规则。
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
| `SDD 闭环` | `wuxi-sdd-loop`（新需求 A1 / 问题修复 A2 端到端闭环，内置前置检索/原料固化与收尾同步） |
| `SDD Wiki / 同步文档 / 导入资料` | `wuxi-sdd-wiki`（贯穿首尾内置自动触发，亦可显式执行：`init` / `ingest` / `query` / `sync` / `lint`） |

### 治理层触发词（按需使用）

| 触发词 | 进入阶段 |
|---|---|
| `SDD 建工作区` | `wuxi-sdd-orchestrator` |
| `SDD 澄清` | `wuxi-sdd-clarify-analyze` |
| `SDD 宪章` | `wuxi-sdd-constitution` |
| `SDD 一致性分析` | `wuxi-sdd-analyze` |
| `SDD 发布审查 / 上线观察` | `wuxi-sdd-release-review`（发布前审批 + 部署留痕与观察窗核查） |
| `SDD 变更控制` | `wuxi-sdd-change-control` |

---

## 模式一：Claude Code（完整本地读写、Shell 与子智能体）

Claude Code 具备完整的文件读写、Bash 执行和 `Agent` 子智能体能力，遵循全部 SDD 协议与工作区隔离门禁：

- **项目入口**：在消费仓库根目录 `CLAUDE.md` 中通过 `@AGENTS.md` 导入统一规范，或显式引用 `wuxi-sdd-shared/protocol/{SDD_PROTOCOL,WORKSPACE_ISOLATION,AGENT_ROUTING}.md`（项目 `.sdd/` 覆写优先）。
- **工作区隔离**：直接使用 Bash 执行 `"$SDD_RESOLVE" worktree create / adopt / check / status / merge / remove`，或配合 Claude Code / Antigravity / Orca 等宿主的 worktree 隔离能力（外部托管目录统一用 `adopt <slug>` 登记厂商中立路径），保证不直接在主检出和基线分支上修改业务代码。
- **Agent 与模型路由（`.sdd/agent-routing.yaml`）**：
  - `agent` 对应 Claude Code 的内置或自定义子智能体（例如只读探索填 `agent: Explore`，自定义 `.claude/agents/<name>.md` 填对应名称，浏览器点验接 Playwright MCP，写 `agent: main` 留在主对话）；
  - `model` 在派发 `Agent` 子对话时传入（如 `opus` / `sonnet` / `haiku`）；留在主对话时仅作推荐提醒；
  - `review` 必须新开只读 `Agent` 子对话；`browser` 严禁顺手改业务代码；任何子对话不得替用户拍板业务决策。
- **证据要求**：所有验证命令必须经 Bash 真实执行，真实记录命令、退出码与时间戳，严禁伪造。

---

## 模式二：Claude Projects / 纯 API 对话（无本地工具降级策略）

当运行在无法直接访问本地文件系统与 Shell 的网页版 Projects / 纯 API 环境时，按以下规则降级（**只能降级执行方式，不能降低质量门禁**）：

### 上下文加载优先级

1. `wuxi-sdd-shared/protocol/SDD_PROTOCOL.md` + `wuxi-sdd-shared/protocol/WORKSPACE_ISOLATION.md`（必须）
2. 当前阶段 `skills/wuxi-sdd-<stage>/SKILL.md`（必须）
3. `workitems/{YYYYMMDD}-{feature-slug}/meta.yaml`（必须）
4. 当前阶段直接依赖的产物（如 `spec.md`、`inputs/SOURCES.md`、`docs/wiki/INDEX.md`、`docs/raw/INDEX.md`）
5. `.sdd/constitution.md` 与启用的 `baselines/`（按需）

### 能力限制与降级

| SDD 动作 | 降级策略 |
|---|---|
| 工作区隔离 | 由用户本地执行 `"$SDD_RESOLVE" worktree create / check`，把输出粘贴给 Claude；未见 `OK` 记为 `[PENDING: worktree check]` |
| 写入本地文件 | 输出完整文件内容并注明相对路径，由用户保存到目标 worktree |
| 执行验证命令 | 输出待执行命令，证据标记 `exit_code: "[PENDING: 请用户执行后填入]"`；**含 `[PENDING]` 不得判定 `pass`** |
| 截图 / 录屏证据 | 记为 `[MANUAL-EVID]`，由用户补齐路径后再更新结论 |

## 平台冲突处理

若本文件与 `wuxi-sdd-shared/protocol/SDD_PROTOCOL.md` 存在冲突，**以更严格的验证闸门为准**。
