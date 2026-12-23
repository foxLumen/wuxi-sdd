# Implementation Plan: [FEATURE NAME]

**Feature**: `{feature-slug}`
**Date**: [DATE]
**Spec**: `workitems/{YYYYMMDD}-{feature-slug}/spec.md`
**Worktree**: `.worktrees/{feature-slug}`（`feat/{feature-slug}`；所有文件改动只落在此目录）

---

## Summary

[按 `FR/AC` 编号说明技术方向与关键取舍（3-5 句话），不重复抄写 `spec.md` 需求正文。]

---

## Technical Context

**语言/版本**: [例如 Java 17 / Python 3.11 / TypeScript 5]
**框架/依赖**: [例如 Spring Boot, MyBatis, Redis]
**存储**: [例如 MySQL, Redis, N/A]
**测试框架**: [例如 JUnit 5, pytest, Vitest]
**目标平台**: [例如 Linux/K8s, Web, Android]
**性能目标**: [无则填 N/A。优化类按 `protocol/PERFORMANCE.md` 在测试策略写明基线、负载、对照、统计口径和正确性判据]
**约束**: [兼容旧接口、灰度发布、不能改表结构等]

---

## Engineering Check

*在方案定稿前完成，实现前再检查一次。*

- [ ] 需求范围清晰，没有隐式扩张。
- [ ] 方案符合现有架构边界。
- [ ] 关键数据一致性规则明确（幂等、事务边界）。
- [ ] 关键接口契约明确（入参/出参/错误码）。
- [ ] 错误处理、重试、幂等、补偿策略明确。
- [ ] 可观测性与告警策略明确。
- [ ] 测试策略覆盖核心场景。
- [ ] 灰度、回滚和兼容策略明确。

---

## Architecture / Design

### Current State

[描述现有系统、相关模块、上下游依赖。]

### Target State

[描述目标架构、模块职责、调用链路。]

### Flow

> 按 `.sdd/agent-routing.yaml` 的 `diagrams` 配置出图：默认使用内联 Mermaid 呈现主流程、时序或架构关系；若环境装有匹配的画图技能且满足触发条件（默认 `complex`），可协同出图并存放在 `workitems/{YYYYMMDD}-{feature-slug}/diagrams/`（相对路径引用，无匹配技能时自动回退 Mermaid）。

```mermaid
flowchart LR
    U[用户/上游] --> E[接口/入口] --> S[领域服务] --> D[数据/下游]
```

---

## File Map

| PLAN-ID | 类型 | 路径 | 责任 | 覆盖 AC |
|---|---|---|---|---|
| PLAN-001 | create\|modify\|test | | | AC-001、AC-002 |
| PLAN-002 | create\|modify\|test | | | AC-003、AC-004 |

---

## Data Model

[引用 `data-model.md`（如存在），或在此简述关键实体、状态和关系。]

---

## API / Contract

[引用 `contracts/*.md`（如存在），或在此说明接口、事件、消息格式变更。]

---

## Error Handling & Consistency

- 幂等策略：
- 并发控制：
- 事务边界：
- 重试策略：[次数、间隔、退避算法]
- 降级策略：

---

## Observability

- Logs: [关键节点日志，含请求 ID、错误码]
- Metrics: [关键指标，如 QPS、P95 latency、错误率]
- Alerts: [告警规则]

---

## Testing Strategy

| TEST-ID | 覆盖 AC | 类型 | 命令/工具 |
|---|---|---|---|
| TEST-001 | AC-001 | unit | |
| TEST-002 | AC-001 | integration | |
| TEST-003 | AC-002 | e2e | |
| TEST-004 | AC-003 | unit | |
| TEST-005 | AC-004 | integration | |

---

## Rollout / Migration

- 灰度策略：
- 向后兼容：
- 回滚方案：
- 数据迁移：[无则填 N/A]

---

## Risks & Tradeoffs

| 风险/决策 | 影响 | 缓解措施 | 替代方案 |
|---|---|---|---|
| | | | |

---

## Handoff to wuxi-sdd-tasks

[列出任务拆分需关注的模块、文件、测试、顺序和依赖，以及可并行的部分。]

- 核心模块：
- 必须优先完成的基础设施：
- 可并行的部分（User Story 间）：
- 需特别注意的依赖顺序：
