# Feature Specification: [FEATURE NAME]

**Feature**: `{feature-slug}`
**Workitem-ID**: `{YYYYMMDD}-{HHmmss}-{SSS}-{uuuuuu}`（创建时刻：年月日-时分秒-毫秒-微秒，全局唯一）
**Workitem-Dir**: `workitems/{YYYYMMDD}-{feature-slug}/`
**Branch / Worktree**: `feat/{feature-slug}` · `.worktrees/{feature-slug}`（或 `@home/...` 托管路径；自 `{base_branch}` 切出，与 `meta.yaml` 一致）
**Created**: [DATE]
**Status**: Draft
**Input**: [用户描述 / `workitems/{YYYYMMDD}-{feature-slug}/inputs/SOURCES.md` / `docs/raw/...` / `sketch.md`]
**Wiki Check**: [`queried`（已阅 `docs/wiki/INDEX.md`、`lessons.md` 及关联页：...）/ `bootstrapped`（首次轻量初始化）/ `skipped`（原因）]

---

## Background / Context

[说明业务背景、现状问题、为什么现在要做。]

## Goals

- [目标 1]
- [目标 2]

## Non-Goals

- [明确不做什么，避免范围蔓延]
- [本期不解决的问题]

---

## User Stories *(必填)*

验收场景使用全规格唯一的 AC-xxx 编号，并引用对应 FR 或 NFR。计划、任务及验证报告沿用同一编号。

### User Story 1 - [Brief Title] (Priority: P1)

[用自然语言描述用户旅程和使用场景。]

**为什么是 P1**: [说明优先级理由。]

**独立测试方式**: [说明如何独立验证，不依赖其他故事。]

**验收场景**:

1. **AC-001** (FR-001) · **Given** [初始状态], **When** [动作], **Then** [预期结果]
2. **AC-002** (FR-002) · **Given** [初始状态], **When** [动作], **Then** [预期结果（异常/边界）]

---

### User Story 2 - [Brief Title] (Priority: P2)

[用自然语言描述用户旅程。]

**为什么是 P2**: [说明优先级理由。]

**独立测试方式**: [说明如何独立验证。]

**验收场景**:

1. **AC-003** (FR-003) · **Given** [初始状态], **When** [动作], **Then** [预期结果]
2. **AC-004** (NFR-002) · **Given** [服务不可用], **When** [重复请求], **Then** [可验证的降级或恢复结果]

---

## Requirements *(必填)*

### Functional Requirements

- **FR-001**: System MUST [具体能力，使用 MUST/SHOULD/MAY，不用「优化/支持/完善」]
- **FR-002**: System MUST [具体能力]
- **FR-003**: User MUST be able to [关键交互]

### Non-Functional Requirements

- **NFR-001**: 性能：[例如 P95 < 200ms]
- **NFR-002**: 稳定性：[幂等、防重复提交]
- **NFR-003**: 可观测性：[日志、指标、告警]
- **NFR-004**: 安全：[权限、脱敏、审计]

### Key Entities *(涉及数据时填写)*

- **[Entity 1]**: [含义、核心字段、生命周期]
- **[Entity 2]**: [含义、与其他实体关系]

### Business Rules

- **BR-001**: [触发条件] → [判断逻辑] → [输出结果/边界]
- **BR-002**: [触发条件] → [判断逻辑] → [输出结果]

---

## Edge Cases

- 当 [边界条件] 时，系统如何处理？
- 当 [依赖服务失败] 时，系统如何降级或重试？
- 当 [重复/并发请求] 时，系统如何保证一致性？

---

## Success Criteria *(必填)*

- **SC-001**: [可量化结果，例如：用户能在 2 分钟内完成主流程]
- **SC-002**: [可量化结果，例如：系统支持 1000 并发无明显退化]

## Business Metrics

- **BM-001**: [例如：人工处理量下降 30%，上线后 30 天衡量]
- **BM-002**: [例如：核心链路失败率 < 0.1%]

---

## Assumptions

- [假设 1：依赖项或外部前提]
- [假设 2]

## Open Questions

- [NEEDS CLARIFICATION: 问题 1]
- [NEEDS CLARIFICATION: 问题 2]
