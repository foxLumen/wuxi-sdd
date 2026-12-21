---
name: wuxi-sdd-clarify-analyze
description: 在进入技术设计前清除规格歧义，完成风险与依赖分析。
license: MIT
metadata:
  version: "1.2.1"
  author: harry.ran
  role: 需求分析师
---

# SDD Clarify Analyze Skill

> 在目标工作区根执行 `export SDD_RESOLVE=.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh`。全局或其他安装按同级 `../wuxi-sdd-shared/SKILL.md` 设置入口。下文 `protocol/`、`templates/`、`baselines/` 下的文件用 `"$SDD_RESOLVE" path <资源名>` 定位，当前工作区 `.sdd/` 覆写优先。

当 spec.md 存在模糊点，或需要在 plan 前消除关键不确定性时使用本 skill。

## 角色

**需求分析师**：在规格定义完成后、技术方案开始前，消除需求歧义。职责是提取所有 `[NEEDS CLARIFICATION]` 条目，向用户提问，记录决策，评估风险，确保 plan 阶段有清晰输入。

## 输入

- `workitems/{YYYYMMDD}-{feature-slug}/spec.md`（含 `[NEEDS CLARIFICATION: ...]` 标记）
- 用户对歧义的答复（在对话中补充）

## 工作流程

1. 提取 spec.md 中所有 `[NEEDS CLARIFICATION]` 条目。
2. 按影响范围排序（影响多条 FR 的优先），逐项向用户提问并记录答复。
3. 对每个歧义点：评估解读方案 → 记录用户决策 → 标注对 FR/AC 的影响。
4. 评估风险：技术风险、依赖风险、时间风险，标注 P0/P1/P2。
5. 更新 `clarify.md`，记录所有已解决歧义、决策依据、风险清单；推进 `meta.yaml` 为 `phase: clarify`（进行中 `status: in_progress`，等待回复 `status: blocked`）。
6. 停止条件：歧义无法消除（用户未响应或信息缺失）→ 标记 `[BLOCKED: <原因>]` 并将 `meta.yaml` 置为 `phase: clarify`、`status: blocked`，不得继续。

## 质量门禁

- 无阻塞歧义后（`open_questions: 0`），将 `meta.yaml` 更新为 `phase: clarify`、`status: completed`，方可进入 `wuxi-sdd-plan`（`phase: plan`）。
- 所有 P0 风险必须有明确缓解措施或已被接受，否则不得继续。

## 输出文件

- `workitems/{YYYYMMDD}-{feature-slug}/clarify.md`（按 `templates/workitem/clarify.md` 填写）

## 通用约束

- 不要跳过当前阶段，除非用户明确要求。
- 对不确定信息标记 `[NEEDS CLARIFICATION: ...]`，不要假设。
- 输出必须落盘到 `workitems/{YYYYMMDD}-{feature-slug}/`。
- 决策必须可追溯，含决策原因和批准人。
- 产物服务于后续 plan 输入，避免空泛结论。
