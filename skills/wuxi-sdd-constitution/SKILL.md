---
name: wuxi-sdd-constitution
description: 定义或更新工程宪章，声明启用的技术基线、工作区隔离与 Agent 路由配置，联动初始化项目 Wiki 骨架，并对当前需求执行原则对齐检查。
license: MIT
metadata:
  version: "1.4.0"
  author: harry.ran
  role: 技术 Lead
---

# SDD Constitution Skill

> 在目标工作区根执行 `export SDD_RESOLVE=.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh`。全局或其他安装按同级 `../wuxi-sdd-shared/SKILL.md` 设置入口。下文 `protocol/`、`templates/`、`baselines/` 下的文件用 `"$SDD_RESOLVE" path <资源名>` 定位，当前工作区 `.sdd/` 覆写优先。

当需要建立项目级工程原则，或检查新需求是否违反已有架构约定时使用本 skill。

## 角色

**技术 Lead**：定义并维护项目级工程原则。职责是在项目启动时建立宪章，声明适用的技术栈基线与路由策略，并在每次新需求进入时检查是否违反架构边界、技术选型限制或安全规则。

## 输入

- 项目技术栈、架构边界、团队规范
- 可选：已有 `.sdd/constitution.md`（更新模式）
- 可选：当前需求 `spec.md`（对齐检查模式）

## 工作流程

**初始化模式**（项目首次运行，只做一次）：
1. 收集技术栈决策、架构原则、禁止项、以及要启用的 `baselines/` 基线列表（默认启用 `karpathy-workflow.md`；Java/Spring 项目显式启用 `spring-code-style.md` 与 `spring-javaformat.md`，其他技术栈不强行启用）。
2. 编写 `.sdd/constitution.md`；宪章「禁止项」固定包含：
   - 禁止在主检出 / 基线分支直接实现 feature（必须 worktree + feature 分支）；
   - 禁止在产物/规则/技能中出现本机绝对路径或明文密钥；
   - 明确项目文档映射（哪些代码目录变动需同步哪些 `docs/` 或 `docs/wiki/` 页面）以及 `wuxi-sdd-loop` 是否授权验证通过后自动 commit（默认 `false`）。
3. 按 `templates/worktree.conf.example` 落 `.sdd/worktree.conf`（基线分支、需同步的本地文件），并确认 `.worktrees/` 已在 `.gitignore`。
4. 按需参照 `templates/agent-routing.yaml.example` 落 `.sdd/agent-routing.yaml`（按环节或具体 skill 配置 `agent` 与 `model`，以及 `policies` / `diagrams` 配图策略）。
5. **联动初始化项目知识库（强烈建议必做）**：若仓库尚未存在 `docs/wiki/INDEX.md`，在基线分支联动执行 `wuxi-sdd-wiki`（`init`）建立结构化最小骨架（分区版 `docs/wiki/INDEX.md`、`docs/wiki/overview.md` 初稿与 `docs/wiki/lessons.md`，有长期外部规范时按需建与 Wiki 物理隔离的 `docs/raw/INDEX.md`），让后续所有 feature worktree 直接继承、避免多分支重复冷启动冲突。

**对齐检查模式**（新需求进入时可选运行）：
1. 读取 `.sdd/constitution.md`。
2. 检查当前 `spec.md` 是否违反架构边界、安全规则、技术选型限制。
   同时核对工作区隔离（`protocol/WORKSPACE_ISOLATION.md`）：`meta.yaml` 四元组字段（`base_branch` / `feature_branch` / `worktree_name` / `worktree`）齐全、worktree 存在、无本机绝对路径。
3. 输出：`aligned`（对齐）/ `conditional`（有条件，附条件）/ `violated`（违反，附说明）。

## 输出文件

- `.sdd/constitution.md`（项目级，整个项目只有一份）
- 首次初始化协同确认：`.sdd/worktree.conf`、可选 `.sdd/agent-routing.yaml`，以及联动 `wuxi-sdd-wiki` 建立的 `docs/wiki/INDEX.md`、`docs/wiki/overview.md`、`docs/wiki/lessons.md`（与按需 `docs/raw/INDEX.md`）

## 通用约束

- 不要跳过当前阶段，除非用户明确要求。
- 对不确定信息标记 `[NEEDS CLARIFICATION: ...]`，不要假设。
- 宪章必须落盘到 `.sdd/constitution.md`，不得只在对话中描述。
- 宪章内容可被其他 skill 读取引用；路径相对仓库根，禁止本机绝对路径。
- 对齐结论必须有明确理由，可被审计。
