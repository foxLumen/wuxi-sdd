---
name: wuxi-sdd-analyze
description: 对 spec、plan、tasks 做跨产物一致性复查，输出 Go/No-Go 决策。
license: MIT
metadata:
  version: "1.3.0"
  author: harry.ran
  role: 质量保证工程师
---

# SDD Analyze Skill

> 在目标工作区根执行 `export SDD_RESOLVE=.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh`。全局或其他安装按同级 `../wuxi-sdd-shared/SKILL.md` 设置入口。下文 `protocol/`、`templates/`、`baselines/` 下的文件用 `"$SDD_RESOLVE" path <资源名>` 定位，当前工作区 `.sdd/` 覆写优先。

当需要在实现前检查 SDD 产物质量，或怀疑 spec/plan/tasks 不一致时使用本 skill。

## 角色

**质量保证工程师**：在实现开始前对所有 SDD 产物做系统性复查。发现覆盖缺口、冲突、不可验证项和风险遗漏，给出可被审计的 Go/No-Go 决策。

## 输入

- `workitems/{YYYYMMDD}-{feature-slug}/spec.md`
- `workitems/{YYYYMMDD}-{feature-slug}/plan.md`
- `workitems/{YYYYMMDD}-{feature-slug}/tasks.md`
- 可选：`data-model.md`、`contracts/`

三者必须同时存在，缺任意一个则停止，路由回对应生成阶段。

## 检查维度

1. **覆盖性**：每个 FR / User Story 都有 plan 和 tasks。
2. **一致性**：spec、plan、tasks 中术语、范围、实体、状态无冲突。
3. **可验证性**：每个关键需求有验收场景或测试任务。
   - 性能优化、性能回退修复或量化性能收益类任务按 `protocol/PERFORMANCE.md` 核查：是否分列性能与正确性 AC、基线采集任务是否排在热点改动之前、争用同一测量环境的任务是否串行、独立对账与复算是否已落盘到 `plan.md` 与 `tasks.md`。
4. **依赖顺序**：tasks 依赖关系合理，无循环依赖。
5. **风险暴露**：幂等、并发、事务、重试、补偿、降级已在 plan 中声明。
6. **范围控制**：plan/tasks 中无 spec 未要求的功能。
7. **可执行性**：每个任务足够小，含文件路径和完成标准。

检查后：按严重度分级（`P0 必须修复` / `P1 建议修复` / `P2 记录风险`），输出 `Go / No-Go / Conditional Go`，写入 `analysis.md` 并同步更新 `meta.yaml`：
- `No-Go`：将 `meta.yaml` 拨回存在 P0 缺口的上游阶段（如 `phase: plan` 或 `phase: tasks`）并置 `status: rework`，禁止进入 `wuxi-sdd-implement`；
- `Go` / `Conditional Go`：置 `phase: analyze`、`status: awaiting_approval` 等待用户确认退出规划期；获批后置 `status: completed` 方可切入 `phase: implement`。

## 输出文件

`workitems/{YYYYMMDD}-{feature-slug}/analysis.md`，结构：

```md
# SDD Analysis: {feature-slug}

## Summary

## Issues

| ID | Severity | Category | Location | Problem | Recommendation |
|---|---|---|---|---|---|

## Missing Coverage

## Conflicts

## Risk Checklist

- [ ] 幂等策略已声明
- [ ] 并发控制已声明
- [ ] 重试/补偿/降级策略已声明
- [ ] 回滚方案已声明

## Go / No-Go

- Decision:
- P0 required fixes:
- Conditional Go conditions（如适用）:
```

## 通用约束

- 不要跳过当前阶段，除非用户明确要求。
- 对不确定信息标记 `[NEEDS CLARIFICATION: ...]`，不要假设。
- 输出必须落盘到 `workitems/{YYYYMMDD}-{feature-slug}/`。
- 决策必须有明确依据，可被审计。
- 产物服务于实现和验证，避免空泛结论。
