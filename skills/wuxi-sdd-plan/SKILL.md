---
name: wuxi-sdd-plan
description: 基于 spec 生成技术实现计划，包括架构方案、数据模型、接口契约、测试策略和风险取舍，自动核对项目知识库并只读已固化输入快照。
license: MIT
metadata:
  version: "1.5.1"
  author: harry.ran
  role: 技术架构师
---

# SDD Plan Skill

> 在目标工作区根执行 `export SDD_RESOLVE=.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh`。全局或其他安装按同级 `../wuxi-sdd-shared/SKILL.md` 设置入口。下文 `protocol/`、`templates/`、`baselines/` 下的文件用 `"$SDD_RESOLVE" path <资源名>` 定位，当前工作区 `.sdd/` 覆写优先。

当 spec 已经基本清晰，需要把「做什么」转换成「怎么做」时使用本 skill。

## 角色与会话分工

- **技术架构师**（按 `.sdd/agent-routing.yaml` 的 `analysis` / `wuxi-sdd-plan` 路由执行；方案起草可由子对话完成，关键架构取舍由主对话向用户确认，见 `protocol/AGENT_ROUTING.md`）：将规格文档翻译成可执行技术方案，对方案的完整性、可行性、风险取舍和可拆解性负责。
- **存量代码调研**：代码库复杂或需摸底上下游依赖时，优先派发**只读调研子对话**（`research` 路由）扫描相关调用链与文件结构，将浓缩调研结果写入 `research.md`，避免大面积读源码撑爆主对话上下文。

## 输入

- `workitems/{YYYYMMDD}-{feature-slug}/spec.md`（必须存在）
- 可选：`workitems/{YYYYMMDD}-{feature-slug}/clarify.md`、`inputs/SOURCES.md` 及已固化快照（存在时只读，**禁止重新抓取外部在线链接**；外部文档改版走 `wuxi-sdd-change-control`）
- 自动核对：`docs/wiki/INDEX.md`、`docs/wiki/lessons.md`（及涉及外部协议时 `docs/raw/INDEX.md`）
- 可选：`.sdd/constitution.md`（工程宪章及启用的技术栈基线）
- `baselines/karpathy-workflow.md`（所有项目默认必读）
- `.sdd/constitution.md` 中声明启用的语言/框架基线（例如 Java/Spring 项目启用 `spring-code-style.md` + `spring-javaformat.md`；非对应技术栈不强行套用）

## 工作流程

1. 读取 `templates/workitem/plan.md` 与 `spec.md`，提取核心需求、约束、成功标准；检查 `spec.md` 的 `Wiki Check`——若尚未检索过项目知识库，自动内置补做一次 `wuxi-sdd-wiki`（`query`；无库时自动轻量冷启动 `init`），优先核对受影响模块的现行架构与 `lessons.md` 避坑条。
2. 研究现有代码结构和上下游依赖（复杂代码库委派只读调研子对话产出 `research.md`）。
3. 生成主计划文档 `plan.md`，包含：
   - 技术上下文（语言、框架、存储、性能目标）
   - 宪章检查（方案符合架构边界、幂等/回滚策略明确）
   - 架构摘要：现状 vs 目标，主流程调用链路（按 `.sdd/agent-routing.yaml` 的 `diagrams` 配置出图：默认内联 Mermaid；若 `skill` 为 `auto` 或指定已安装的画图技能且满足 `trigger` 条件——默认 `complex` 涵盖跨系统拓扑、多泳道协作、评审级插图或动画——则协同出图并落盘至 `workitems/{YYYYMMDD}-{feature-slug}/{output_dir}/`（默认 `diagrams/`）且保留绘图脚本，相对路径引用；无匹配技能时静默回退 Mermaid）
   - 文件改动图（File Map：每条 `PLAN-xxx` 映射到对应 `AC`）
   - 错误处理与一致性策略
   - 可观测性规划（日志、指标、告警）
   - 测试策略（每条 `AC` 有对应 `TEST-xxx`，覆盖正常/边界/异常）
   - 上线与回滚策略
   - 风险与取舍
4. 按需生成：
   - `data-model.md`（涉及数据结构变更时，使用 `templates/workitem/data-model.md`）
   - `contracts/{endpoint}.md`（涉及 API/事件变更时）
5. 若 `.sdd/constitution.md` 启用了特定语言/格式基线（如 Java/Spring 的 `spring-code-style` / `spring-javaformat`），在测试与校验计划中显式加入对应检查步骤。
6. 在 `plan.md` 末尾写「给 `wuxi-sdd-tasks` 的输入摘要」：核心模块、优先顺序、可并行部分、关键依赖；按正交状态机更新 `meta.yaml` 为 `phase: plan`（初稿 `draft`、若尚有原料快照摄取或领域详稿未补全则置 `partial`、待确认架构取舍置 `awaiting_approval`、全部门禁达标后置 `completed`）。
7. **停止条件**：`spec.md` 存在阻塞性歧义时停止，路由 `wuxi-sdd-clarify-analyze`；技术栈或关键边界不明确时必须询问，不假设。

## 质量门禁

- Plan 必须能解释为什么采用当前方案（每个关键决策有替代方案和取舍理由）。
- 数据一致性、幂等、并发、回滚、监控、灰度要按实际场景考虑，不能泛写「待实现」。
- 每条 AC 必须有技术落点（`PLAN-xxx`），不得遗漏。
- 测试策略必须覆盖：正常路径、边界条件、异常路径。

## 输出文件

- `workitems/{YYYYMMDD}-{feature-slug}/plan.md`（必须，按 `templates/workitem/plan.md`）
- `workitems/{YYYYMMDD}-{feature-slug}/data-model.md`（涉及数据结构时，按 `templates/workitem/data-model.md`）
- `workitems/{YYYYMMDD}-{feature-slug}/contracts/{name}.md`（涉及接口变更时）
- `workitems/{YYYYMMDD}-{feature-slug}/research.md`（代码库复杂时）

## 通用约束

- 不要跳过当前阶段直接写代码，除非用户明确要求。
- 对不确定信息使用 `[NEEDS CLARIFICATION: ...]` 标记，不要假设。
- 输出必须落到明确文件路径，默认使用 `workitems/{YYYYMMDD}-{feature-slug}/`，路径相对仓库根，禁止本机绝对路径。
- 技术决策必须可追溯（`PLAN-xxx`/`TEST-xxx` 编号）。
- 产物要服务于后续实现和验证，避免空泛口号。
