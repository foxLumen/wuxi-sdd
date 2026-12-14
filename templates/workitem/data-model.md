# Data Model: [FEATURE NAME]

**Feature**: `{feature-slug}`
**Plan**: `workitems/{YYYYMMDD}-{feature-slug}/plan.md`

---

## Entity Overview

| Entity | 含义 | 归属模块 | 持久化方式 |
|---|---|---|---|
| [Entity] | [说明] | [系统/模块] | [DB/Cache/Event/N/A] |

---

## Entity Details

### [Entity Name]

**用途**: [实体用途]

**字段**:

| Field | Type | Required | 说明 | 约束 |
|---|---|---|---|---|
| id | string | yes | 唯一标识 | immutable |

**状态机**（按 `.sdd/agent-routing.yaml` 的 `diagrams` 配置：默认内联 Mermaid；复杂/评审级视图且有匹配画图技能时可协同出图落盘 `diagrams/`）：

```mermaid
stateDiagram-v2
    [*] --> INIT
    INIT --> PROCESSING
    PROCESSING --> SUCCESS
    PROCESSING --> FAILED
```

**业务规则**:

- [规则 1]
- [规则 2]

**索引 / 查询模式**:

- [索引或查询方式]

---

## 实体关系

```mermaid
erDiagram
    ENTITY_A ||--o{ ENTITY_B : contains
```

---

## 数据一致性

- 事务边界：
- 幂等键：
- 冲突处理：
- 补偿策略：
- 历史数据兼容性：

---

## 数据迁移

- 是否需要：
- 迁移策略：
- 回滚方案：
