# 发布审查与上线观察: [FEATURE NAME]

> 本文件覆盖两段门禁：**上半场（发布前审查）** 决定是否放行部署；**下半场（部署与上线观察）** 记录真实发布版本、上线冒烟、观察窗指标与最终收口/回滚结论。

## 元数据

- **Feature ID**: `{feature-slug}`
- **Workitem-ID**: `{YYYYMMDD}-{HHmmss}-{SSS}-{uuuuuu}`
- **发布负责人**:
- **创建日期**:

---

## 一、发布前审查（Pre-Release Gate）

### 追溯链路

- Spec: `workitems/{YYYYMMDD}-{feature-slug}/spec.md`
- Plan: `workitems/{YYYYMMDD}-{feature-slug}/plan.md`（含 Observability 与回滚方案）
- Tasks: `workitems/{YYYYMMDD}-{feature-slug}/tasks.md`
- Review: `workitems/{YYYYMMDD}-{feature-slug}/review.md`（如有）
- Verify: `workitems/{YYYYMMDD}-{feature-slug}/verify.md`（结论必须为 `pass` 或 `conditional_pass`）
- Evidence: `workitems/{YYYYMMDD}-{feature-slug}/verify-log.md` · `evidence/`

### 变更摘要

### 风险与回滚预案

- 运行风险:
- 安全风险:
- 回滚触发条件与操作步骤（引自 `plan.md` 并确认可执行）:
- 条件通过风险（如适用）:

### 发布前闸门

- [ ] 100% FR/NFR 映射到 AC
- [ ] 100% AC 映射到 TEST 和 EVID
- [ ] 0 个高优先级未解决缺陷
- [ ] 必需截图 / 录屏 / L3 / E2E 证据齐全
- [ ] 独立代码审查结论为 `approve`（或已登记豁免理由）
- [ ] 回滚路径与监控/告警项已就绪
- [ ] 相关文档 / `docs/wiki/` 同步状态已确认

### 发布审批结论

- **[ ] approve　　[ ] reject　　[ ] conditional_approve**

#### conditional_approve 约束（如适用）

- 条件:
- Owner:
- Deadline:

### 上线计划

- 目标环境与灰度顺序:
- 计划观察窗口（如 30min / 24h）:
- 重点观察指标与告警（对齐 `plan.md` Observability）:

---

## 二、部署与上线观察（Post-Deploy Observation）

### 部署留痕

| 阶段 / 环境 | 部署时间 | 发布版本 / Commit / 镜像 | 灰度范围 | 部署方式（CI/CD 或项目发布流程） | 执行人 |
|---|---|---|---|---|---|
| staging / 预发 | | | 100% | | |
| prod / 灰度 | | | 10% → 100% | | |

### 上线后冒烟核验（真实命令 / 交互证据）

| Check ID | 检查项（健康检查 / 核心主链路） | 命令或路径 | 实际结果 / 退出码 | 时间 |
|---|---|---|---|---|
| SMOKE-001 | | | | |

### 观察窗指标核查（对照 `plan.md` Observability）

- **观察起止时间**: `[YYYY-MM-DD HH:mm] ~ [YYYY-MM-DD HH:mm]`
- **错误率 / 异常日志**: `[基线 vs 发布后，有无新增 5xx/异常栈]`
- **延迟 / 吞吐 / 资源**: `[P95/P99、CPU/内存/队列积压]`
- **告警状态**: `[无新增告警 / 已触发告警及处理]`
- **核心业务数据核对**: `[关键指标或抽样数据是否符合预期]`

### 观察结论

- **[ ] stable**（观察达标，先置 `observe: completed`，触发 `wuxi-sdd-wiki` (`sync`) 完成知识归并后正式关单 `phase: closeout` / `status: completed`）
- **[ ] monitoring**（暂未达标但无恶化 → 值守人：`[name]`，下次复查时间：`[time]`）
- **[ ] rollback**（触发回滚 → 填写下方回滚与复盘记录）

### 回滚与经验沉淀（仅 `rollback` 时填写）

- **回滚原因与触发信号**:
- **回滚版本与完成时间**:
- **回滚后恢复验证证据**:
- **经验台账登记**: 已通过 `wuxi-sdd-wiki` (`sync`) 将根因以高危 `candidate` 记入 `docs/wiki/lessons.md`（ID: `L-xxx`），并路由回修复闭环。
