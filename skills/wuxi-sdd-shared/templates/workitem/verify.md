# 验证报告: [FEATURE NAME]

**Feature**: `{feature-slug}`
**验证日期**: [DATE]
**Worktree / Branch**: `.worktrees/{feature-slug}` · `feat/{feature-slug}` @ `[HEAD 短哈希]`（`"${SDD_RESOLVE:-.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh}" worktree check` 退出码 0；证据均在此目录产生）
**共享资源占用**: [端口 / 容器 / 数据库由哪个 worktree 的产物提供；无则填 N/A]

---

## 验证范围

- 规格版本：`spec.md`（[版本/日期]）
- 验证对应 AC 列表：[AC-001, AC-002, AC-003, AC-004]
- 测试命令最后执行时间：

---

## 逐条验证结果

沿用计划或草图中的测试编号。执行后，从 `verify-log.md` 引用最近一次有效记录的 EVID、时间和结果。未执行的测试保留“待验证”，其余结果栏留空。

| TEST-ID | AC | 类型 | EVID-ID | 执行时间 | 命令或操作 | 退出码 | 实测结果或附件 | 结论 |
|---|---|---|---|---|---|---|---|---|
| TEST-001 | AC-001 | unit | | | | | | 待验证 |
| TEST-002 | AC-001 | integration | | | | | | 待验证 |
| TEST-003 | AC-002 | e2e | | | | | | 待验证 |
| TEST-004 | AC-003 | unit | | | | | | 待验证 |
| TEST-005 | AC-004 | integration | | | | | | 待验证 |

---

## 截图 / 录屏证据（如有）

| EVID-ID | 类型 | 场景 | 文件 | 覆盖 AC |
|---|---|---|---|---|
| [引用执行记录的编号] | screenshot | [场景描述] | `evidence/...` | AC-002 |

---

## 覆盖摘要

- 验收通过：[n] 条
- 验收失败：[n] 条
- 已知缺口：[描述]

---

## 结论

**[ ] pass　　[ ] fail　　[ ] conditional_pass**

### conditional_pass 约束（如适用）

- Owner：
- 过期时间：
- 风险描述：
- 回滚方案：

---

## 后续行动

- [失败项修复任务 / 下一步]
