---
name: wuxi-sdd-review
description: 以新鲜上下文、只读权限对当前 worktree 的完整变更执行独立代码与单测审查，按 SDD_PROTOCOL 风险矩阵与 review_policy 把关，输出 review.md。Use when SDD 代码审查、实现完成后 code review、检查单测有效性、合并前审查。
license: MIT
metadata:
  version: "1.4.0"
  author: harry.ran
  role: 代码审查工程师
---

# SDD Review Skill（独立代码与测试审查）

> 在目标工作区根执行 `export SDD_RESOLVE=.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh`。全局或其他安装按同级 `../wuxi-sdd-shared/SKILL.md` 设置入口。下文 `protocol/`、`templates/`、`baselines/` 下的文件用 `"$SDD_RESOLVE" path <资源名>` 定位，当前工作区 `.sdd/` 覆写优先。

当实现完成（或单个重要 Phase 完成），按 `protocol/SDD_PROTOCOL.md` 的 `lane × risk_level` 矩阵或项目 `policies.review_policy`（兼容 `require_independent_review: true`）需要独立审查时使用本 skill。

## 角色与会话分工

**代码审查工程师**（遵循 `protocol/AGENT_ROUTING.md` 的 `review` / `wuxi-sdd-review` 路由）：
- **核心原则**：代码实现者不得充当自己唯一的 Reviewer。
- **默认会话**：由主对话派发**新开干净上下文、只读权限**的审查子对话执行（推荐异构强推理模型做交叉盲审）。
- **降级模式**：宿主不支持子对话时，可由独立人工评审补齐；若只能当前会话显式重读完整 diff 与规格做盲审，必须在 `review.md` 头部标注 `mode: self-review (degraded)`。**命中强制独立审查（扩展流、`risk_level: high`、`review_policy: always` 或 `require_independent_review: true`）时，仅凭降级自审不得放行合并。**

## 输入

- 目标 worktree 内的完整变更：`git diff <base_branch>...HEAD` 及暂存、未暂存与未跟踪改动
- `workitems/{YYYYMMDD}-{feature-slug}/spec.md`（简易流为 `sketch.md`）与 `meta.yaml`
- 可选：`plan.md`、`tasks.md`、`.sdd/constitution.md`

## 审查维度（7 项必检）

1. **规格覆盖**：每条目标 `FR` / `AC` 均有代码落点，边界与异常路径无遗漏。
2. **范围守纪**：改动严格落在 `plan.md` File Map（或 `sketch.md` 范围）内，无范围外重构、未声明依赖或顺手修历史问题；顺带复核是否存在未识别的 `high` 风险改动。
3. **正确性与边界**：空值/零值、并发竞争、幂等、事务边界、超时重试、资源释放与错误传播。
4. **安全与合规**：鉴权正反例、输入校验、注入防护、敏感信息脱敏，**严禁明文密钥与本机绝对路径**。
5. **单元测试有效性审计（重点）**：覆盖正常/边界/异常路径，无恒真断言、只测 mock 返回值、把被测核心逻辑 mock 掉或擅自跳过/弱化既有测试。性能优化类任务必读 `protocol/PERFORMANCE.md` 核查基线、对照变量、脱敏与对账设计（最终复测由 `verify` 执行）。
6. **工程宪章与技术基线**：符合 `.sdd/constitution.md` 红线及启用的 `baselines/` 规范。
7. **文档与 Wiki 联动**：接口契约、数据模型、业务规则或环境配置有实质变化时，确认已同步或标记合入后触发 `wuxi-sdd-wiki`。

## 工作流程

1. 确认处于目标 worktree（可参考 `"$SDD_RESOLVE" worktree check`），读取完整变更（含已提交、暂存、未暂存与未跟踪文件）。
2. 对照 `spec.md`（或 `sketch.md`）、`plan.md` 与 `.sdd/constitution.md` 完成 7 维度审查。
3. 按严重度归类：
   - **P0（阻塞，必须修复）**：需求遗漏、逻辑错误、并发/数据安全缺陷、越权/硬编码密钥、违规绕过/弱化测试、明显违反宪章红线；
   - **P1（建议修复）**：可读性/可维护性隐患、边界测试偏薄、文档滞后；
   - **P2（备注建议）**：非阻塞微调或后续技术债（记入待处理，不强制本期改）。
4. 落盘 `workitems/{YYYYMMDD}-{feature-slug}/review.md`（按 `templates/workitem/review.md`）输出结论并更新 `meta.yaml`：
   - `approve`（0 个 P0）→ `phase: review, status: completed`，切入 `phase: verify, status: pending`；
   - `request_changes`（≥ 1 个 P0）→ 拨回 `phase: implement, status: rework`；
   - `comment` → 仅预审/非门禁审查使用，不得替代合并前 `approve`。

## 质量门禁与通用约束

- **严禁在 `wuxi-sdd-review` 中直接修改业务代码**；存在未解决 P0 时不得输出 `approve`。
- 每条 P0/P1 意见须给出精确的 `文件路径:行号`、根因与可执行建议，禁止空泛评价。
- 路径一律相对仓库根，禁止本机绝对路径；不确定点标 `[NEEDS CLARIFICATION: ...]`。
