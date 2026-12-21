---
name: wuxi-sdd-review
description: 以新鲜上下文、只读权限对当前 worktree 的代码与测试 diff 执行独立代码审查，核查需求覆盖、范围边界、并发/安全风险及单测有效性，输出 review.md 与 approve/request_changes 结论。Use when SDD 代码审查、实现完成后 code review、检查单测有效性、合并前审查。
license: MIT
metadata:
  version: "1.2.1"
  author: harry.ran
  role: 代码审查工程师
---

# SDD Review Skill（独立代码与测试审查）

> 在目标工作区根执行 `export SDD_RESOLVE=.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh`。全局或其他安装按同级 `../wuxi-sdd-shared/SKILL.md` 设置入口。下文 `protocol/`、`templates/`、`baselines/` 下的文件用 `"$SDD_RESOLVE" path <资源名>` 定位，当前工作区 `.sdd/` 覆写优先。

当实现完成（或单个重要 Phase 完成）、准备进入 `wuxi-sdd-verify` 或合并之前，对代码与测试变更执行独立审查时使用本 skill。

## 角色与会话分工

**代码审查工程师**（遵循 `protocol/AGENT_ROUTING.md` 与 `.sdd/agent-routing.yaml` 的 `review` / `wuxi-sdd-review` 配置）：
- **核心原则：代码实现者不得充当自己唯一的 Reviewer。**
- **默认会话**：由主对话派发**新开干净上下文、只读权限**的审查子对话执行（不继承编码对话的试错上下文与思维定势；推荐在配置中选用与编码不同的强推理 `model` 做交叉盲审）。
- **降级模式**：若运行平台不支持子对话，必须先显式重读 `git diff` 与 `spec.md`，逐条按下方 7 个维度盲审，并在 `review.md` 头部标注 `mode: self-review (degraded)`。

## 输入

- 目标 worktree 内的完整变更：`git diff <base_branch>...HEAD`（若含未提交改动一并检查 `git diff`）
- `workitems/{YYYYMMDD}-{feature-slug}/spec.md`（简易流为 `sketch.md`）
- 可选：`plan.md`（File Map 与架构决策）、`tasks.md`、`.sdd/constitution.md`（工程宪章及启用的语言基线）

## 审查维度（7 项必检）

1. **规格覆盖**：每条目标 `FR` / `AC` 是否都有对应代码落点，异常与边界路径是否遗漏。
2. **范围守纪**：修改的文件是否严格落在 `plan.md` File Map（或 `sketch.md` 范围）内；是否夹带范围外重构、未声明依赖或顺手修复历史问题。
3. **正确性与边界**：空值/零值/集合为空、并发竞争、幂等性、事务边界、超时重试、资源释放与错误传播。
4. **安全与合规**：鉴权正反向检查、输入校验、SQL/命令/XSS 注入防护、敏感信息脱敏、**严禁明文密钥与本机绝对路径**。
5. **单元测试有效性审计（重点）**：
   - 行为改动是否具备对应单元/集成测试，覆盖正常、边界、异常三类路径；
   - 是否存在「恒真断言」「只测 mock 返回值」「把核心被测逻辑本身 mock 掉」的伪覆盖；
   - 是否擅自删除、跳过（`skip`/`ignore`/`@Disabled`）或弱化既有测试断言。
6. **工程宪章与技术基线**：是否遵守 `.sdd/constitution.md` 红线及启用的 `baselines/` 规范（如简洁优先、命名清晰、启用的风格与格式化要求）。
7. **文档与 Wiki 联动**：接口契约、数据模型、业务规则或环境配置有实质变更时，是否同步了相关文档或需要标记在合入后触发 `wuxi-sdd-wiki` 归并。

## 工作流程

1. 确认处于目标 worktree（可参考 `"$SDD_RESOLVE" worktree check`），核对 `git diff --stat` 与完整 diff 内容。
2. 对照 `spec.md`、`plan.md` 与 `.sdd/constitution.md` 逐项完成 7 个维度审查。
3. 按严重度归类问题：
   - **P0（阻塞，必须修复）**：需求遗漏、逻辑错误、并发/数据安全缺陷、越权/硬编码密钥、违规绕过/弱化测试、明显违反宪章红线；
   - **P1（建议修复）**：可读性差、可维护性隐患、边界测试偏薄、文档滞后；
   - **P2（备注/优化建议）**：非阻塞微调建议或后续技术债（记入 `tasks.md` 待处理，不强制本期改）。
4. 形成明确结论并落盘到 `workitems/{YYYYMMDD}-{feature-slug}/review.md`（按 `templates/workitem/review.md`）：
   - `approve`：0 个 P0 问题，可进入 `wuxi-sdd-verify` 或合并；
   - `request_changes`：存在 ≥ 1 个 P0 问题，路由回 `wuxi-sdd-implement`（由编码子对话最小 diff 修复后复审）；
   - `comment`：仅在用户要求预审/非门禁审查时使用，不得替代合并前 `approve`。
5. 按正交状态机更新 `meta.yaml`：审查中 `phase: review, status: in_progress`；若结论为 `approve`，先置 `phase: review, status: completed` 再切入 `phase: verify, status: pending`；若为 `request_changes`，拨回 `phase: implement, status: rework`。

## 质量门禁

- **严禁在 `wuxi-sdd-review` 中直接修改业务代码**（保持审与写分离）。
- 每条 P0/P1 意见必须给出精确的 `文件路径:行号`、问题根因和可执行修改建议，禁止空泛评价（如「代码质量不错」「注意一下异常处理」）。
- 存在未解决 P0 时不得输出 `approve`。

## 输出文件

- `workitems/{YYYYMMDD}-{feature-slug}/review.md`（按 `templates/workitem/review.md` 填写）

## 通用约束

- 不要跳过当前阶段直接宣称通过，除非用户明确豁免并在 `meta.yaml` 留痕。
- 对不确定意图标 `[NEEDS CLARIFICATION: ...]`，不要脑补业务规则。
- 路径一律相对仓库根，禁止本机绝对路径。
- 审查意见必须可追溯到具体代码行与需求/宪章条款。
- 产物服务于拦截缺陷与保障测试质量，避免吹毛求疵制造无意义返工。
