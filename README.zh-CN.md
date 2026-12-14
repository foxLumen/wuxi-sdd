# 吾析 SDD 插件（`wuxi-sdd`）

一套平台中立、面向 AI 辅助开发的规格驱动交付规范，支持 Cursor、Claude Code、Codex、Antigravity 等 agent 按同一数据流、扁平路由和工作区隔离机制稳定交付。

## 核心流程

### 标准流（多模块 / 有设计需要）

```text
[wuxi-sdd-wiki:query*] → wuxi-sdd-specify → wuxi-sdd-plan → wuxi-sdd-tasks → wuxi-sdd-implement → wuxi-sdd-review → wuxi-sdd-verify → [merge] → [wuxi-sdd-wiki:sync]
```

### 简易流（改动文件 ≤ 3 / 单点配置 / 原型）

```text
[wuxi-sdd-wiki:query*] → wuxi-sdd-sketch → wuxi-sdd-implement → [merge] → [wuxi-sdd-wiki:sync*]
```

### 端到端闭环（新需求 A1 / 问题修复 A2）

```text
wuxi-sdd-loop（Phase A 前置检索/原料固化与门禁 → Phase B 实现与审查 → Phase C 分层验收与三振修复 → Phase D 正式结论与 Wiki 统一收口）
```

> **内置知识闭环（`wuxi-sdd-wiki`）**：`wuxi-sdd-wiki` 不再是纯可选旁路，而是默认内置在流程首尾（亦可随时显式单独调用）——开工前由入口技能自动检索 `docs/wiki/INDEX.md` 与 `lessons.md`（标准流+首次无库时自动轻量冷启动 `init`），外部/在线原始材料按生命周期分治到项目级 `docs/raw/`（`wuxi-sdd-wiki ingest`）与工作区级 `workitems/<id>/inputs/`（Phase A 一次性固化）；合回后统一走单入口 `wuxi-sdd-wiki (sync)` 一次完成对账补录、Wiki 归并与踩坑经验登记。

### 治理层（按需叠加，不强制）

| 目的 | Skill |
|---|---|
| 需求骨架梳理、单次输入固化与三档路径判断 | `wuxi-sdd-sketch` |
| 多 feature 并行隔离、拆分与合回调度 | `wuxi-sdd-orchestrator` |
| 规格歧义消除 | `wuxi-sdd-clarify-analyze` |
| 工程宪章、技术基线配置与首次 Wiki 骨架联动（项目级） | `wuxi-sdd-constitution` |
| 实现前跨产物联检 | `wuxi-sdd-analyze` |
| 实现后独立代码与单测审查 | `wuxi-sdd-review` |
| 证据化验证 | `wuxi-sdd-verify` |
| 正式发布审查与部署后上线观察 | `wuxi-sdd-release-review` |
| 需求变更、外部文档改版与工作区中途拆分管理 | `wuxi-sdd-change-control` |

详细选用指南见 `skills/INDEX.md`。

## Skill 角色体系（15 个技能）

| Skill | 角色 | 路由环节键 | 主要产物 |
|---|---|---|---|
| `wuxi-sdd-sketch` | 产品经理 | `analysis` | `sketch.md` |
| `wuxi-sdd-specify` | 资深需求分析师 | `analysis` | `spec.md` |
| `wuxi-sdd-clarify-analyze` | 需求分析师 | `analysis` | `clarify.md` |
| `wuxi-sdd-plan` | 技术架构师 | `analysis` + `research` | `plan.md`（+ data-model / contracts / research） |
| `wuxi-sdd-tasks` | 技术专家 | `analysis` | `tasks.md`（+ subagent-prompts/） |
| `wuxi-sdd-implement` | 软件工程师 | `coding` | 代码 + 单元测试 + `tasks.md` |
| `wuxi-sdd-review` | 代码审查工程师 | `review`（强制新鲜只读） | `review.md` |
| `wuxi-sdd-verify` | 测试工程师 | `browser`（L3 只读取证） | `verify.md` + `evidence/` |
| `wuxi-sdd-loop` | 交付闭环编排者 | 编排全链路（含三振止损） | `verify-log.md` / `verify-failures.md` |
| `wuxi-sdd-analyze` | 质量保证工程师 | `review` | `analysis.md` |
| `wuxi-sdd-wiki` | 知识库与文档治理专员 | `docs` | `docs/raw/`、`docs/wiki/`（`INDEX.md`、`lessons.md`）、统一收口同步/补录 |
| `wuxi-sdd-release-review` | 发布经理 | `review` | `release.md`（发布前审查 + 部署留痕与上线观察） |
| `wuxi-sdd-orchestrator` | 项目经理 | `analysis` | worktree 分配、拆分/变基/合回、`.conflict-log.md` |
| `wuxi-sdd-change-control` | 变更经理 | `analysis` | `CR-xxx` 回写 spec/plan/tasks 或拆分 worktree |
| `wuxi-sdd-constitution` | 技术 Lead | `analysis` | `.sdd/constitution.md` |

## 会话分工、模型路由与配图策略（0.5.1+）

- 协议：`protocol/AGENT_ROUTING.md`（三条核心原则：主对话是唯一人机拍板口；写与审隔离、浏览器取证与改代码隔离；扁平 `agent` / `model` 路由）。
- 配置：`templates/agent-routing.yaml.example` → 消费仓库 `.sdd/agent-routing.yaml`（可选；路由仅配 `agent` 与 `model` 且支持按 skill 名覆写；`diagrams` 节支持配置默认 Mermaid 与外部画图技能自动协同/回退）。

## 工作区隔离与拆分合回（强制，0.4.0+ / 0.5.0 加固）

**一个 workitem = 一个 feature 分支 + 一个独立 git worktree。**

- 协议：`protocol/WORKSPACE_ISOLATION.md`（门禁、并行隔离边界、拆分、叠分支级联变基、合回策略）。
- **脚本**：`scripts/sdd-worktree.sh`（`create` / `adopt` / `check` / `status` / `sync` / `rebase` / `merge` / `remove` / `prune`），项目无关，兼容 macOS bash 3.2 与多 Agent 外部托管工作区（Antigravity / Orca / Codex / Pi / DeepSeek / Cursor / Claude）。
- **四元组与厂商中立路径**：`meta.yaml` 解耦 `feature_id`、`feature_branch`、`worktree_name`（工作区显示名）与 `worktree`（仓库相对路径 / `@sibling/...` / `@home/...` / `@external/...`），`sync` 对外部工作区自动使用 `copy`，`merge` 默认保留外部宿主物理目录防止破坏活动会话句柄。

## 路径约定

skill、模板、协议中的路径一律相对消费仓库根（`.sdd/...`、`workitems/...`、`.worktrees/...`、`docs/wiki/...`、`docs/raw/...`）。禁止本机绝对路径、用户名与明文密钥，保证插件可在任意项目、任意机器复用。

## 项目安装与更新

在解包后的插件根目录执行下列命令。先检查目标路径与预演清单。需要 Git 工作区根、Bash 3.2 以上和较新的 Git。macOS 已做脚本测试，未验证其他系统或远程市场发现。

```bash
: "${PROJECT:?请先设置目标 Git 工作区根目录 PROJECT}"
./scripts/install-to-project.sh "$PROJECT" --with-skills --dry-run
./scripts/install-to-project.sh "$PROJECT" --with-skills
(cd "$PROJECT" && .sdd/scripts/sdd-worktree.sh status)
```

- 只同步项目协议时省略 `--with-skills`。安装后核对 `.sdd/worktree.conf` 的基线分支。配置只接受模板列出的六个键，不执行脚本。同步列表默认留空，只添加两端均已忽略且不含凭据的普通文件。
- `create --dir` 和 `SDD_WORKTREE_DIR` 支持项目内已忽略的相对目录、`@home/...` 和 `@sibling/...`。禁止绝对路径、上级目录、Git 元数据目录和软链接。自动同步会检查完整路径，拒绝凭据目录与常见密钥文件。
- 两种安装方式都会写入 `.sdd/LICENSE` 和 `.sdd/THIRD_PARTY_NOTICES.md`。分发项目资产时请保留这两份文件，单独分发技能时请附上 [MIT 许可全文](LICENSE)。
- 更新前先预演。安装器保留已有工作区与路由配置，会将有差异的受管文件备份到 Git 目录下并显示路径。扫描失败时已写入的文件仍在。恢复时先比较，再按相对路径还原所需文件。
- 卸载前对照安装清单与版本控制记录，只移除本次新增的副本。恢复原文件，仅在不再需要时移除新增的忽略规则。保留工作区、项目宪章、自定义配置、工作项和知识库。
- 首次试用可参考[预约核销示例](examples/reservation.md)。未安装绘图技能时用 Mermaid。需要禁用外部绘图时，将 `diagrams.skill` 设为 `none`。使用 Wuxi Fig 时另行安装并指定 `wuxi-fig`。
- 本版不自动迁移并删除其他工作区。已有修改请在原工作区继续。合并或清理前应确认分支、已暂存与未暂存状态、忽略文件和备份。
- [隐私说明](PRIVACY.md) · [安全报告](SECURITY.md) · [第三方声明](THIRD_PARTY_NOTICES.md) · [MIT](LICENSE) · harry.ran · [联系](mailto:cchr01@proton.me)

| 插件源 | 消费仓库 |
|---|---|
| `skills/wuxi-sdd-*` | 加 `--with-skills` 安装到 `.agents/skills/` |
| `LICENSE`、`THIRD_PARTY_NOTICES.md` | `.sdd/` 下的同名文件（两种安装方式均保留） |
| `skills/INDEX.md` | `.sdd/skills-INDEX.md` |
| `protocol/` `templates/workitem/` `baselines/` `scripts/sdd-worktree.sh` | `.sdd/` 同名子目录 |
| `templates/worktree.conf.example` | `.sdd/worktree.conf`（仅首次） |
| `templates/agent-routing.yaml.example` | `.sdd/agent-routing.yaml`（仅首次） |
| `adapters/{cursor,claude,antigravity}/` / `rules/AGENTS.md` / `plugin.json` | `.sdd/adapters-*` / `.sdd/rules-AGENTS.md` / `.sdd/sdd-plugin.json` |

## 版本

| 版本 | 变更 |
|---|---|
| 0.9.3 | 统一单技能路由覆盖键为 `wuxi-sdd-<name>`，并将隐私政策链接对齐公开仓库的 `master` 分支。 |
| 0.9.2 | 安装协议和模板时同步 MIT 许可及第三方声明，15 个技能标明许可。修复部分 UTF-8 环境下的升级与变基提示，并确保解压后安装的工作区脚本可执行。 |
| 0.9.1 | 统一自定义目录校验，检查同步路径中的敏感目录，修复工作区状态误报。验收编号贯穿规格到验证，允许按策略保留工作区。 |
| 0.9.0 | 工作区配置改为六字段数据解析，限制本地文件同步，核对分支登记，停用自动迁移和强制释放旧工作区，安装前检查文件冲突。 |
| 0.8.1 | 对齐五端插件与 `agentskills.io` 技能元数据规范：移除 `rules/AGENTS.md` 顶部冗余 frontmatter、清理三端 vendor `plugin.json` 非标字段、将 Codex/通用市场清单切换至 `.agents/plugins/marketplace.json` |
| 0.8.0 | 插件与 15 个子技能彻底切换至专属命名空间 `wuxi-sdd` / `wuxi-sdd-*`（移除通用 `sdd` / `sdd-workflow` 别名防撞名，消费仓库仍兼容保留 `.sdd/` 目录与 `sdd-worktree.sh`）；`rules/AGENTS.md` 新增通用零遥测护栏；`baselines/karpathy-workflow.md` 新增紧凑单键 AI 提交尾注规范（`Agent: <工具>/<模型>[-<推理程度>]`）；配图示例联动 `wuxi-fig` |
| 0.7.0 | 引入跨 Agent 工作区兼容架构与四元组解耦（`sdd-worktree.sh` 新增 `adopt`、厂商中立路径编码 `<rel>`/`@sibling`/`@home`/`@external`、同机严检与异机按分支容错、外部宿主 `merge` 防误删、`create --dir`、`status` 展示 `NAME` 与 `[phase:status]`）；重构 `meta.yaml` 为完全正交的 `phase`（12 阶段，尾站 `closeout`）× `status`（9 个通用阶段内生命周期状态）双层状态机，补齐规划态退出硬门禁并修正 `wuxi-sdd-clarify-analyze` 非法 `cleared` 状态；新增插件守卫规则 `rules/AGENTS.md` 与 `adapters/antigravity/GEMINI.md` |
| 0.6.0 | 将 `wuxi-sdd-wiki` 升级为贯穿首尾的内置知识闭环（`constitution` 联动 `init`、`sketch`/`specify`/`plan`/`loop` 内置前置 `query` 与轻量冷启动、`loop`/`verify`/`release-review` 内置收尾统一 `sync`）；合并原 `sync` 与 `reflect` 为单一 `sync` 收口入口；建立双层原始资料治理（项目级 `docs/raw/` 走 `wuxi-sdd-wiki ingest`，工作区级 `workitems/<id>/inputs/` 在 Phase A 一次性固化，外部文档中途改版走 `wuxi-sdd-change-control`） |
| 0.5.3 | 将配图约定升级为配置驱动：在 `agent-routing.yaml.example` 新增可选 `diagrams` 节（`default: mermaid`、`skill: auto \| <skill-name> \| none`、`trigger: complex \| always \| manual`、`output_dir`），协议/技能/模板全面解耦具体画图技能名，无匹配技能时静默回退内联 Mermaid |
| 0.5.2 | 将 `wuxi-sdd-release-review` 扩展为「发布前审查 + 部署留痕与上线观察」两段式闭环（状态机补齐 `approved → deployed → released / rolled_back`，回滚自动沉淀高危经验至 `docs/wiki/lessons.md`）；在协议、模板与核心技能补全「内联 Mermaid + 可选协同 `wuxi-fig`」双层配图约定 |
| 0.5.1 | 精简 `AGENT_ROUTING.md` 与 `agent-routing.yaml.example`（移除冗余 `profile` / `mode` 层，仅保留三条核心原则与扁平 `agent`/`model` 配置及完整注释，支持按 skill 名覆写模型）；将文档一致性同步、活知识库与项目级经验台账（`docs/wiki/lessons.md` 频次晋升闸门）三合一收口为 `wuxi-sdd-wiki`，总技能数精简至 15 个 |
| 0.5.0 | 新增 `AGENT_ROUTING.md`、`wuxi-sdd-review`、`wuxi-sdd-wiki`；`sdd-worktree.sh` 新增 `merge` / `rebase --onto` / `remove --merged` 并修复相对软链与 slug 匹配缺陷；修正 Claude Code 适配层与安装 hook 重复拷贝问题 |
| 0.4.2 | 加入通用的 `wuxi-sdd-loop` 开发与验证流程 |
| 0.4.1 | 明确「切开点 = 合回点 = `meta.yaml.base_branch`」，`remove --delete-branch` 按 `meta.base_branch` 判定 |
| 0.4.0 | 强制 git worktree + feature 分支隔离；统一 `.sdd/` 相对路径；新增 `install-to-project.sh` |

## 规范基线

| 编号 | 基线 | 文件 | 适用范围 |
|---|---|---|---|
| B-001 | 工程工作流基线 | `baselines/karpathy-workflow.md` | 所有项目（默认启用） |
| B-002 | Spring 代码风格 | `baselines/spring-code-style.md` | Java/Spring 项目（按 `.sdd/constitution.md` 启用） |
| B-003 | spring-javaformat | `baselines/spring-javaformat.md` | Java/Spring 项目（按 `.sdd/constitution.md` 启用） |

## 平台适配

- Cursor: `adapters/cursor/AGENTS.md`
- Claude Code / Projects: `adapters/claude/CLAUDE.md`
- Antigravity（含跨 Orca / Codex / Pi / DeepSeek 协同）: `adapters/antigravity/GEMINI.md`
- 插件级通用护栏规则: `rules/AGENTS.md`
