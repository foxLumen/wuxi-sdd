---
name: wuxi-sdd-specify
description: 将用户需求与外部原始材料转成可评审、可验证的规格说明，内置前置项目知识库检索（无库时轻量冷启动）与工作区输入快照固化。
license: MIT
metadata:
  version: "1.5.2"
  author: harry.ran
  role: 资深需求分析师
---

# SDD Specify Skill

> 在目标工作区根执行 `export SDD_RESOLVE=.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh`。全局或其他安装按同级 `../wuxi-sdd-shared/SKILL.md` 设置入口。下文 `protocol/`、`templates/`、`baselines/` 下的文件用 `"$SDD_RESOLVE" path <资源名>` 定位，当前工作区 `.sdd/` 覆写优先。

当用户需要把需求写成可评审、可验证、可作为后续 plan/tasks 输入的规格说明时使用本 skill。

## 角色

**资深需求分析师**（按 `.sdd/agent-routing.yaml` 的 `analysis` / `wuxi-sdd-specify` 路由执行；长规格可由子对话起草初稿，不确定点与最终拍板统一由主对话向用户确认，见 `protocol/AGENT_ROUTING.md`）：与业务方协作，将粗糙的用户需求翻译成结构化规格文档。职责是澄清「做什么」和「如何验收」，不涉及「怎么实现」。对模糊点负责，对范围边界负责，对验收标准的可测试性负责。

## 输入

- 用户原始需求。
- 可选：在线文档（飞书 / Wiki / Notion / Figma / Issue）或外部文件（PRD / PDF / Office / 接口文档 / 截图 / 旧系统说明）。
- 自动前置检索：`docs/wiki/INDEX.md`、`docs/wiki/lessons.md`（及按需 `docs/raw/INDEX.md`）。
- 可选：`workitems/{YYYYMMDD}-{feature-slug}/sketch.md` 与已固化的 `inputs/SOURCES.md`（草图已存在时必读）。

## 工作流程

0. **工作区隔离（前置，不可跳过）**：确定 `{feature-slug}` 后准备独立 worktree（协议见 `protocol/WORKSPACE_ISOLATION.md`）：
   - **CLI / 非 Antigravity 场景**：续作/吃当前未合入提交时 `create {slug} --base <当前分支>`，否则 `create {slug}`（支持 `--dir`）；
   - **Antigravity / 宿主托管工作区场景**（凡含 Antigravity 参与的多 Agent 协同，优先由 Antigravity 建区以免分支冲突且供 Orca/Codex/Pi/DeepSeek 共享）：在宿主已创建的 worktree 内运行 `"$SDD_RESOLVE" worktree adopt {slug} [--name "<显示名>"] [--base <branch>]`；
   - 已存在则 `check`。之后**在该 worktree 内**落盘一切产物；纯流程/文档类例外才在主检出登记 `isolation_override`。
1. **内置前置知识检查（自动，无需用户先手动喊 `wuxi-sdd-wiki`）**：
   - 若 `docs/wiki/INDEX.md` 已存在 → 自动按 `wuxi-sdd-wiki`（`query`）只读检索 `INDEX.md`、`lessons.md`（匹配相关模块避坑条）及 0–3 篇关联主题页（如 `sketch.md` 已检过且无新增模块，可直接沿用）；
   - 若 `docs/wiki/INDEX.md` 不存在 → 自动触发 `wuxi-sdd-wiki`（`init` 轻量冷启动），仅扫现有 `README.md`、`docs/` 与顶层目录快速建立最小 `docs/wiki/INDEX.md` + `docs/wiki/lessons.md`（不阻塞主流程），并提示后续可显式执行 `wuxi-sdd-wiki init` 补深架构页。
2. **工作区原始输入固化（有在线/外部资料时一次性完成）**：
   - 仅服务于本次需求的 PRD / 飞书文档 / PDF / Excel / 原型截图 → 固化到当前 worktree 的 `workitems/{YYYYMMDD}-{feature-slug}/inputs/`：建 `inputs/SOURCES.md`（登记 `SRC-xxx`、原文 URL/来源、拉取日期、版本、脱敏状态）并落静态 Markdown 快照/提取摘要/关键图片（在线文档借助已安装外部工具抓取，无工具则引导粘贴关键段，**绝不只留裸 URL**；大二进制与敏感原件不入 git，脱敏后留摘要）；
   - 若资料属于跨需求长期复用的权威协议/规范 → 提示或联动 `wuxi-sdd-wiki`（`ingest`）入项目级 `docs/raw/` 并在 `spec.md` 引用相对路径；
   - 后续 `plan` / `tasks` / `implement` / `verify` 只读已固化快照，若中途外部文档改版统一走 `wuxi-sdd-change-control`。
3. 在 worktree 内初始化 `workitems/{YYYYMMDD}-{feature-slug}/meta.yaml`（按 `templates/workitem/meta.yaml`）：生成 Workitem-ID，写入 `create`/`adopt` 输出的 `base_branch` / `feature_branch` / `worktree_name` / `worktree`，置 `phase: specify`（起草中 `status: draft`，存在阻塞歧义 `open_questions > 0` 时置 `status: blocked` 转 `wuxi-sdd-clarify-analyze`，无阻塞歧义且达标后置 `status: awaiting_approval` 或 `completed`）。
4. 读取 `templates/workitem/spec.md`，按模板生成完整 spec（头部 Branch / Worktree 与 meta.yaml 一致；`Input` 引用 `inputs/SOURCES.md` 或 `docs/raw/...`；`Wiki Check` 如实记录 `queried` / `bootstrapped` / `skipped`）。
5. 逐项明确写出：
   - 背景与目标、非目标（范围边界）
   - 用户故事与优先级（P1/P2/P3），每个验收场景分配唯一的 AC-xxx，关联对应的 FR/NFR。跨故事连续编号，后续修改保留原有编号
   - 功能需求（FR-xxx）、非功能需求（NFR-xxx）
   - 关键实体（如涉及数据模型）
   - 业务规则（触发条件 + 判断逻辑 + 输出结果）
   - 边界与异常场景
   - 成功标准（量化）、业务指标
   - 配图（按需）：涉及多角色业务流、用户旅程或复杂状态流转时，按 `.sdd/agent-routing.yaml` 的 `diagrams` 配置出图（默认内联 Mermaid；若 `skill` 为 `auto` 或指定已安装的画图技能且满足 `trigger` 条件，则协同出图并落盘至 `workitems/{YYYYMMDD}-{feature-slug}/{output_dir}/`，默认 `diagrams/`，相对路径引用；无匹配技能时静默回退 Mermaid）
6. 对模糊点（含外部资料与现行 Wiki/代码冲突之处）使用 `[NEEDS CLARIFICATION: ...]` 标记，不做实现设计。
7. **停止条件**：存在重大歧义（一条需求有两种以上合理解读）时停止，说明歧义点，等待澄清，不自行选择。

## 质量门禁

- `meta.yaml` 含 `base_branch` / `feature_branch` / `worktree_name` / `worktree`（或主检出纯文档例外已登记 `isolation_override`），worktree 真实存在；缺失则停止。
- 每条 FR 必须可验证，不使用「优化」「支持」「完善」等模糊动词（使用 MUST/SHOULD/MAY）。
- 每个 User Story 有独立验收方式，不依赖其他故事。
- 业务规则必须说明触发条件、判断逻辑、输出结果，不能只写结论。
- 成功标准尽量量化（耗时、准确率、失败率、人工处理量下降比例等）。
- 每个 User Story 的验收场景至少覆盖正常路径和一个异常/边界路径。

## 输出文件

- `workitems/{YYYYMMDD}-{feature-slug}/spec.md`（按 `templates/workitem/spec.md` 填写）
- `workitems/{YYYYMMDD}-{feature-slug}/meta.yaml`（正交 `phase: specify` / `status` + 工作区四元组）
- 按需：`workitems/{YYYYMMDD}-{feature-slug}/inputs/SOURCES.md` 与外部资料快照/摘要（有外部/在线输入时）
- 首次轻量冷启动时：`docs/wiki/INDEX.md`、`docs/wiki/lessons.md`

## 通用约束

- 不要跳过当前阶段直接写代码，除非用户明确要求。
- 对不确定信息使用 `[NEEDS CLARIFICATION: ...]` 标记，不要假设。
- 输出必须落到明确文件路径，默认使用 `workitems/{YYYYMMDD}-{feature-slug}/`；路径相对仓库根，禁止本机绝对路径。
- 需求、边界、取舍、风险、验收标准必须可追溯（FR/NFR → AC → 测试与证据）。
- 产物要服务于后续实现和验证，避免空泛口号。
