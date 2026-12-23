---
name: wuxi-sdd-specify
description: 将用户需求与外部原始材料转成可评审、可验证的规格说明，内置前置项目知识库检索（无库时轻量冷启动）与工作区输入快照固化。
license: MIT
metadata:
  version: "1.7.0"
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

0. **工作区隔离（前置）**：按 `protocol/WORKSPACE_ISOLATION.md` 准备独立 worktree（CLI 用 `create`，Antigravity / 宿主托管场景先建区再 `adopt`，已存在则 `check`），之后在该 worktree 内落盘全部产物；主检出纯文档例外须登记 `isolation_override`。
1. **前置知识检查与输入固化**：`docs/wiki/INDEX.md` 已存在则自动 `wuxi-sdd-wiki`（`query`），不存在则自动轻量冷启动 `init`。单次外部/在线资料一次性固化到 `workitems/{YYYYMMDD}-{feature-slug}/inputs/`（`SOURCES.md` + 静态快照/脱敏摘要，绝不只留裸 URL；跨需求长期资料走 `wuxi-sdd-wiki ingest` 入 `docs/raw/`）。后续阶段只读快照，外部改版走 `wuxi-sdd-change-control`。
2. 在 worktree 内初始化 `meta.yaml`（按 `templates/workitem/meta.yaml`）：写入 Workitem-ID、工作区四元组、按 `protocol/SDD_PROTOCOL.md` 事前六问判定的 `lane` 与 `risk_level`，置 `phase: specify`（存在阻塞歧义 `open_questions > 0` 时置 `blocked` 转 `wuxi-sdd-clarify-analyze`，达标后置 `awaiting_approval` 或 `completed`）。
3. 读取 `templates/workitem/spec.md`，按模板生成完整 spec（头部与 `meta.yaml` 一致，`Input` 与 `Wiki Check` 如实填写），逐项明确写出：
   - 背景与目标、非目标（范围边界）、用户故事与全局唯一 `AC-xxx`（关联 `FR/NFR`）
   - 功能需求（`FR-xxx`，用 MUST/SHOULD/MAY）、非功能需求（`NFR-xxx`）、关键实体、业务规则（触发条件 + 判断逻辑 + 输出结果）、边界与异常、量化成功标准与业务指标
   - **专项触发钩子**：异常排查/修复按 `templates/workitem/reproduction.md` 引用首次现场与原场景回归；性能优化/回退修复/量化收益必读 `protocol/PERFORMANCE.md` 分列性能与正确性 AC；需配图时按 `.sdd/agent-routing.yaml` 的 `diagrams` 配置出图（默认内联 Mermaid）。
4. 对模糊点（含外部资料与现行 Wiki/代码冲突）标 `[NEEDS CLARIFICATION: ...]`，不做实现设计；存在重大歧义时停止等待澄清。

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
