# Cursor 平台适配指南（SDD）

本文件描述在 Cursor 中运行 SDD 流程的操作规则。
**平台中立的协议约束见 `.sdd/protocol/SDD_PROTOCOL.md`、`.sdd/protocol/WORKSPACE_ISOLATION.md` 与 `.sdd/protocol/AGENT_ROUTING.md`，本文件只描述 Cursor 特有的操作方式。**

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

## 安装布局（消费仓库）

| 插件源 | 落到消费仓库 |
|---|---|
| `skills/wuxi-sdd-*` | 加 `--with-skills` 安装到 `.agents/skills/` |
| `skills/INDEX.md` | `.sdd/skills-INDEX.md` |
| `protocol/*.md` | `.sdd/protocol/` |
| `templates/workitem/` | `.sdd/templates/workitem/` |
| `templates/worktree.conf.example` | `.sdd/worktree.conf`（仅首次拷贝；后续同步不覆盖） |
| `templates/agent-routing.yaml.example` | `.sdd/agent-routing.yaml`（仅首次拷贝；后续同步不覆盖） |
| `baselines/` | `.sdd/baselines/` |
| `scripts/sdd-worktree.sh` | `.sdd/scripts/sdd-worktree.sh` |
| `adapters/cursor/AGENTS.md` | `.sdd/adapters-cursor-AGENTS.md` |
| `plugin.json` | `.sdd/sdd-plugin.json`（记录已安装版本） |

项目安装：`./scripts/install-to-project.sh <目标仓库> --with-skills`。

## Agent 与模型路由（Cursor）

遵循 `.sdd/protocol/AGENT_ROUTING.md`，在 `.sdd/agent-routing.yaml` 中直接按环节（或具体 skill 名）填写 `agent` 与 `model`：

- `agent` 对应 Cursor 的 `Task` `subagent_type`（例如项目自定义 `.cursor/agents/codegen.md` 填 `agent: codegen`；浏览器验收配合 Browser/Playwright MCP；写 `agent: main` 则留在主对话）。
- `model` 在子对话（`Task`）调用时传入（若目标 `.cursor/agents/<name>.md` 已锁定模型则遵循其自身配置不覆盖）；`agent: main` 留在主对话时 `model` 仅作推荐提醒。
- `review` 必须新开只读 `Task` 子对话（不继承编码上下文）；`browser` 严禁顺手修改业务代码。

## 工作区隔离（Cursor 操作方式）

协议：`.sdd/protocol/WORKSPACE_ISOLATION.md`（一个 workitem = 一个 feature 分支 + 一个 git worktree）。

- 新 feature：在主检出运行 `.sdd/scripts/sdd-worktree.sh create <slug> [--dir <路径>]`，或在 Cursor Cloud / 外部宿主（如 Antigravity / Orca）创建工作区后在其中运行 `adopt <slug> [--name "<显示名>"]` 纳管；同一窗口内只处理一个 feature。
- Agent 每次进入 implement / verify 先跑 `check <slug>`；非 0 时停止并报告「当前目录 vs 期望 worktree」，不得就地改文件。
- 子智能体提示词写明工作目录 = 目标 worktree；共享 worktree 并行时禁止子智能体修改 `tasks.md` 或执行 `git` 写操作（需要独立构建/提交时用子 worktree 树形并行）。
- 本机端口 / Docker / 数据库跨 worktree 共享：起本地栈前 `status` 看占用，验证记录写清由哪个 worktree 的产物提供。
- 完成后使用 `.sdd/scripts/sdd-worktree.sh merge <slug> [--rebase] [--strategy merge|ff|squash]` 合回 `base_branch`（外部托管目录默认保留以保护宿主句柄，必要时加 `--remove-external`）；远程 PR 已合入时用 `remove <slug> --delete-branch --merged`。
- Cursor Cloud Agent / `best-of-n-runner` 自带独立 worktree，等价满足本协议；本地 Agent 不会自动创建，必须显式 `create`。

## 文件操作与工具映射

- 所有产物写入 `workitems/{YYYYMMDD}-{feature-slug}/`（相对仓库根，位于该 feature 的 worktree 内；单次外部/在线输入快照固化于 `inputs/`）；项目级长期原料写入 `docs/raw/`，项目活知识库与经验台账写入 `docs/wiki/`。
- 宪章写入 `.sdd/constitution.md`；基线从 `.sdd/baselines/` 读取，不得凭记忆推断。
- 执行验证命令使用 Shell 工具，**禁止伪造退出码**，必须记录真实命令、退出码与时间戳。
- 若工作区存在多个仓库（monorepo），在 `meta.yaml` 的 `repo_root` 字段中明确记录目标仓库相对路径。

## 推荐 `.cursor/rules` 配置

在项目根目录创建 `.cursor/rules/sdd-workflow.mdc`（`alwaysApply: true`）：

```markdown
---
alwaysApply: true
---
当前项目使用 SDD 流程。操作前先读取 .sdd/protocol/SDD_PROTOCOL.md、.sdd/protocol/WORKSPACE_ISOLATION.md、.sdd/protocol/AGENT_ROUTING.md 和 .sdd/skills-INDEX.md。
产物目录 workitems/{YYYYMMDD}-{feature-slug}/（含单次输入 inputs/），项目原料池 docs/raw/INDEX.md，项目知识库与经验台账 docs/wiki/INDEX.md，模板 .sdd/templates/workitem/，基线 .sdd/baselines/。
每个 workitem 必须在独立 git worktree（.worktrees/{slug}）+ feature 分支内进行：
落盘前 `.sdd/scripts/sdd-worktree.sh create <slug>`，implement/verify 前 `check <slug>`，完成后 `merge <slug>`。
所有路径相对仓库根，禁止本机绝对路径。
```

## 平台冲突处理

若本文件与 `.sdd/protocol/SDD_PROTOCOL.md` 存在冲突，**以更严格的验证闸门为准**。
若需要降低闸门，必须在 `meta.yaml` 中记录 override 原因并获得用户确认。
