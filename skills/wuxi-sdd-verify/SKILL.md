---
name: wuxi-sdd-verify
description: 对实现结果做证据化验证并输出 pass/fail/conditional_pass 结论，首轮全绿直写 verify.md、多轮修复或实验落 verify-log.md，支持浏览器分离取证与按需 Wiki 收口。
license: MIT
metadata:
  version: "1.9.2"
  author: harry.ran
  role: 测试工程师
---

# SDD Verify Skill

> 在目标工作区根执行 `export SDD_RESOLVE=.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh`。全局或其他安装按同级 `../wuxi-sdd-shared/SKILL.md` 设置入口。下文 `protocol/`、`templates/`、`baselines/` 下的文件用 `"$SDD_RESOLVE" path <资源名>` 定位，当前工作区 `.sdd/` 覆写优先。

正式验收时使用。按 `protocol/SDD_PROTOCOL.md`「审查策略与兼容优先级」核对新旧键及风险矩阵，必审项先确认独立 `approve` 覆盖当前实现。满足「草图内验收」时复用 `sketch.md`，无需另建报告。只读适用的验证矩阵、证据与阶段门禁。

## 角色与会话分工

- **测试工程师**（遵循 `protocol/AGENT_ROUTING.md`）：坚持证据优先，每项结论必须有可重现的真实命令或交互证据，禁止推断或伪造退出码。
- **浏览器点验分离**：涉及 UI/交互/视觉（L3）验收时，按 `.sdd/agent-routing.yaml` 的 `browser` 路由委派专用只读浏览器子对话取证并保存截图到 `evidence/`，**严禁顺手修改业务代码**。

## 输入

- `spec.md`（简易流可为 `sketch.md`）、`meta.yaml`
- 按适用条件读取：`plan.md`、`tasks.md`、`review.md`、`verify-log.md`、`.sdd/constitution.md`
- 当前 worktree 代码与测试结果

## 工作流程

0. **工作区与完整差异门禁**：运行 `"$SDD_RESOLVE" worktree check {feature-slug}` 确认退出码 0，核对当前 HEAD 为待验证的最终实现，并在 `verify.md` 头部记录 worktree / 分支 / HEAD 短哈希。按 `protocol/SDD_PROTOCOL.md` 核对完整变更（`git diff <base_branch>...HEAD` 及暂存/未暂存/未跟踪改动），确认无未识别的高风险变化或越界修改。
1. 读取 `spec.md`（或 `sketch.md`）中的所有 AC / SC 与 TEST 编号。
2. **逐条验证与记录（不重复抄写）**：
   - 同一工作区内，最后一次相关改动后且未受条件变化影响的有效记录（含由草图转正式验证时的已有 EVID）可直接引用；缺少记录或受改动影响的检查重新执行并分配新 EVID。
   - **首次全绿通过**：直接将每条 TEST 的 EVID、时间、命令/操作、退出码与实测结果写入 `verify.md`（若有范围外/历史问题 `ISS-xxx`，记入 `verify.md` 对应可选小节），无需另写内容重复的 `verify-log.md`。
   - **多轮记录**：一旦出现验收失败重试、异常复现排查或性能多轮实验，当轮直接追加到 `verify-log.md` 保留全部历史轮次，最后在 `verify.md` 引用每项测试最近一次有效 EVID。
3. **按变更类型与专项钩子补齐证据**（合并 `SDD_PROTOCOL.md` 验证矩阵与项目要求）：
   - **性能优化 / 回退修复 / 量化收益（含简易流）**：必读 `protocol/PERFORMANCE.md`，复测最终版本及可追溯隔离基线，独立对账并复算脱敏逐轮数据，完成 `evidence/README.md`（或等价复盘）并在 `verify.md` 相对链接，分别给出性能和正确性结论。仅触及性能敏感路径保留前后测量。
   - **异常排查与修复**：按 `protocol/SDD_PROTOCOL.md`「异常现场与复现」和 `templates/workitem/reproduction.md` 核对记录；验收中首次发现异常先留现场再重试；修复时引用修复前后证据，说明原场景、相邻路径、未验证条件和剩余风险。
   - **本地栈占用**：需本地端口/容器/数据库时先跑 `"$SDD_RESOLVE" worktree status`；**最终服务必须由本 worktree 构建**。性能基线服务仅作隔离对照，在 `verify.md`「共享资源占用」分别记录两版服务与资源归属。
4. 若 `.sdd/constitution.md` 启用了特定栈基线，核查对应风格/格式化与单测覆盖（正常/边界/异常）。
5. 写入 `verify.md` 最终结论（`pass` / `fail` / `conditional_pass`，未执行项标待验证、证据留空）并同步 `meta.yaml`：验证中 `in_progress`（分批 `partial`），`pass` 置 `phase: verify, status: completed`，`conditional_pass` 待签字置 `awaiting_approval`（签字后 `completed`），`fail` 拨回 `phase: implement, status: rework`。
6. `fail`、未签字或未完成必检项时保留现场并停止合回。通过后按下方策略处理。

## 实现约束与质量门禁

- **不得修改实现代码**；发现范围内缺陷路由回 `wuxi-sdd-implement` / `wuxi-sdd-loop` 修复；不得伪造命令或退出码。
- `conditional_pass` 必须写明 Owner、过期时间、风险描述与回滚方案。
- `check` 未通过、最终构建不来自本 worktree 或借用主检出产物时停止验收，不得 `pass`（仅 `protocol/PERFORMANCE.md` 允许的隔离基线可跨区作对照）。
- 任一 AC 缺测试、缺真实通过记录，或 `TEST/AC/EVID` 编号不一致 → 不得 `pass`；命中强制独立审查但仅有降级自审不得放行合并。
- 性能优化缺可比基线、逐轮附件、可复算复盘或准确性对账不得 `pass`；未达标或差异未解释判 `fail`；先核查脱敏再提交。
- **本次未复现不能单独证明修复**：偶发问题需核对观察窗口、命中/尝试数及能验证修复机制的证据；证据不足保持待验证。

## 输出文件

- `workitems/{YYYYMMDD}-{feature-slug}/verify.md`（按 `templates/workitem/verify.md` 填写）
- 按需：`verify-log.md`（失败重试、异常复现或性能多轮实验时）、`evidence/`（截图、日志、性能复盘等）

## Commit、合回与收口策略

**verify 产物（`verify.md`、`meta.yaml` 及按需的 `verify-log.md`）须随最终验收状态一并提交；修复循环的每次 fix 提交须同带 `tasks.md`（简易流带 `sketch.md`）。**

- **正式验收**：获准提交时一并暂存 `verify.md`、`meta.yaml` 及对应审查、日志和附件。按实际结论记录，`conditional_pass` 需签字后才可放行。
- **发现 bug → fix → re-verify**：先合提 `fix(<scope>): ...`（代码 + 测试 + `tasks.md`/`sketch.md`），复测通过后再提交验收结论与 `verify-log.md`、`meta.yaml`。
- **合并与清理**：由 Loop 编排时将验收结论交回 Phase D，统一办理发布审批和合回。独立执行时按需先交 `wuxi-sdd-release-review`，核对 `SDD_PROTOCOL.md`「合并前提」全部满足后，按 `protocol/WORKSPACE_ISOLATION.md` 合回与清理。
- **独立合回后**：本地交付在 `base_branch` 记录 `merged_into`，置 `phase: closeout, status: completed`。按 `protocol/SDD_PROTOCOL.md` 的 Wiki 收口条件，仅当存在长期业务规则、全局映射、横切技术机制、配置、环境变化、可复用经验或产出性能复盘时触发 `wuxi-sdd-wiki`（`sync`）。线上交付按发布观察流程收口。

禁止在主检出补验、禁止 `meta.yaml` 状态更新晚于 `verify.md` 单独提交。路径一律相对仓库根，禁止本机绝对路径。
