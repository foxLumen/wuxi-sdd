---
name: wuxi-sdd-release-review
description: >-
  发布前全链路追溯审查与部署后上线观察闭环（两段式）：
  阶段一（发布前审查）核验追溯链路、回滚方案与监控就绪并输出 approve/reject/conditional_approve；
  阶段二（部署与上线观察）记录实际部署版本与环境、执行上线冒烟并对照 plan.md Observability 核查观察窗指标，
  输出 stable/monitoring/rollback 结论；关单或触发回滚时内置衔接 wuxi-sdd-wiki (sync) 归并新真相或以高危 candidate 记入 docs/wiki/lessons.md。
  Use when 发布审查、发布前门禁、上线前检查、部署后观察、上线冒烟、灰度观察、发布收口、回滚复盘。
license: MIT
metadata:
  version: "2.3.1"
  author: harry.ran
  role: 发布经理
---

# SDD Release Review Skill（发布前审查 · 部署与上线观察）

> 在目标工作区根执行 `export SDD_RESOLVE=.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh`。全局或其他安装按同级 `../wuxi-sdd-shared/SKILL.md` 设置入口。下文 `protocol/`、`templates/`、`baselines/` 下的文件用 `"$SDD_RESOLVE" path <资源名>` 定位，当前工作区 `.sdd/` 覆写优先。

覆盖交付最后两道关口：**阶段一（发布前审查）** 决定能否放行上线；**阶段二（部署与上线观察）** 确认真实上线后的稳定度并完成最终关单或回滚闭环。

## 角色与边界

**发布经理**（遵循 `protocol/AGENT_ROUTING.md`）：
- 对全链路追溯完整性、风险可控性与上线后真实稳定状态负责。
- **平台与部署解耦**：本 skill **不硬编码具体部署命令**（如 `kubectl`、`docker compose` 或项目专属部署脚本）；实际发布动作委托给消费仓库自身的 CI/CD、发布文档或配套环境技能执行，本 skill 负责标准化门禁、留痕与观察期证据核查。
- **不直接改业务代码**：发现缺陷或上线回归时路由回 `wuxi-sdd-implement` / `wuxi-sdd-loop` 修复。

## 输入

- `workitems/{YYYYMMDD}-{feature-slug}/verify.md`（结论必须为 `pass` 或 `conditional_pass`）
- `workitems/{YYYYMMDD}-{feature-slug}/spec.md`、`plan.md`（重点读 Observability 与 Rollout/Rollback）、`tasks.md`、`meta.yaml`
- 可选：`review.md`、目标环境的部署记录 / 健康检查入口 / 日志与监控面板输出

---

## 工作流程

### 阶段一：发布前审查（Pre-Release Gate）

1. **前置核验**：确认 `verify.md` 结论为 `pass` 或 `conditional_pass`（`fail` 直接拒绝）；若启用了 `wuxi-sdd-review`，确认 `review.md` 为 `approve`（无未解 P0）。
2. **全链路追溯**：核对 `FR/NFR → AC → PLAN → T → TEST → REVIEW → EVID` 链路完整，无漏验项。
3. **风险与回滚核查**：确认灰度顺序、向后兼容性、回滚触发条件与回滚步骤可执行，且 `plan.md` 中声明的日志、指标、告警项在目标环境可观测。
4. **写入 `release.md` 上半场**（按 `templates/workitem/release.md`），输出发布审批结论并同步 `meta.yaml`：
   - `approve` → `phase: release`、`status: completed`（随 feature 分支提交后执行 `merge` 合入 `base_branch`）；
   - `conditional_approve` → 必须明确条件、Owner、Deadline（待签字时 `phase: release, status: awaiting_approval`，签字后 `completed`）；
   - `reject` → 说明阻断项，将 `meta.yaml` 拨回目标上游阶段（`phase: implement` 或 `verify`）并置 `status: rework`。

---

### 阶段二：部署留痕与上线观察（Post-Deploy Observation）

在通过阶段一审批并由项目 CI/CD / 发布流程执行部署后触发（可与阶段一跨会话、跨时间执行）：

1. **部署留痕**：在 `release.md` 下半场记录目标环境（预发 / 灰度 / 生产）、部署时间、发布版本/Commit/镜像、灰度范围、执行方式与执行人；在 `base_branch` 收口跟进中更新 `meta.yaml` 为 `phase: observe`、`status: in_progress`（同步补齐 `merged_into`，不回写已合并的 feature 分支）。
2. **上线冒烟核验**：执行只读健康检查与核心主链路冒烟（或由浏览器子对话做受控页面点验），在 `release.md` 记录真实命令/路径、结果与时间戳（**严禁口头宣称正常或伪造结果**）。
3. **观察窗核查**：在约定观察窗口内，逐项对照 `plan.md` Observability 与发布前基线：
   - **错误率与日志**：是否有新增 5xx、未捕获异常栈、关键错误日志飙升；
   - **延迟与资源**：P95/P99 延迟、吞吐、CPU/内存/连接池/队列积压是否正常；
   - **告警与业务数据**：有无触发新增告警，核心业务数据抽样是否一致。
4. **输出观察结论并收口**：
   - **`stable`（观察通过）**：
     - 先置 `phase: observe`、`status: completed`；
     - 若尚未完成知识收口，内置衔接执行 `wuxi-sdd-wiki`（`sync`）归并长期真相并确认无遗漏经验条目，最终在 `base_branch` 收口提交中将 `meta.yaml` 推进为 `phase: closeout`、`status: completed`。
   - **`monitoring`（继续观察）**：
     - 指标暂未完全收敛但无恶化趋势，必须写明**值守人**与**下次复查时间**，保持 `phase: observe`、`status: in_progress`。
   - **`rollback`（触发回滚）**：
     - 立即按预案执行回滚并记录**回滚后恢复验证证据**；
     - 将 `meta.yaml` 置为 `phase: observe`、`status: rework`（切入修复分支/worktree 后拨回 `phase: implement`、`status: rework`）；
     - **自动触发统一收口沉淀**：内置调用 `wuxi-sdd-wiki`（`sync` 模式，无代码改动时直接走经验登记分支）将线上回归根因以**高危 `candidate`** 登记到项目级 `docs/wiki/lessons.md`，推动评估补强测试用例或 `.sdd/constitution.md` 红线，随后路由回 `wuxi-sdd-loop` 修复闭环。

---

## 质量门禁

- 不得直接修改实现代码或业务测试。
- 阶段一结论只能是 `approve` / `reject` / `conditional_approve`；`conditional_approve` 缺条件/Owner/Deadline 不得放行。
- 阶段二结论只能是 `stable` / `monitoring` / `rollback`；无真实冒烟与观察窗记录不得输出 `stable`。
- 触发 `rollback` 后未记录恢复证据和 `docs/wiki/lessons.md` 高危条目不得关闭该次事故。

## 输出文件

- `workitems/{YYYYMMDD}-{feature-slug}/release.md`（按 `templates/workitem/release.md` 填写上下半场）
- `workitems/{YYYYMMDD}-{feature-slug}/meta.yaml`（按正交状态机推进 `release: awaiting_approval/completed` → `observe: in_progress/completed|rework` → `closeout: completed`）
- 仅 `rollback` 时同步更新：`docs/wiki/lessons.md`（高危 `candidate` 条目）

## 通用约束

- 不要跳过发布前审查直接宣告上线稳定，除非用户明确豁免并记录在 `release.md`。
- 对无法核实的环境指标标记 `[NEEDS CLARIFICATION: ...]` 或 `[待确认]`，不得猜测正常。
- 所有路径相对仓库根，禁止本机绝对路径与明文凭证。
- 每条审批、冒烟与观察结论必须可审计、可追溯。
- 不在本 skill 内写死任何特定项目的部署脚本或服务器地址。
