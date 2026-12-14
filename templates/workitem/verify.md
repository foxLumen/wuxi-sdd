# 验证报告: [FEATURE NAME]

**Feature**: `{feature-slug}`
**验证日期**: [DATE]
**Worktree / Branch**: `.worktrees/{feature-slug}` · `feat/{feature-slug}` @ `[HEAD 短哈希]`（`sdd-worktree.sh check` 退出码 0；证据均在此目录产生）
**共享资源占用**: [端口 / 容器 / 数据库由哪个 worktree 的产物提供；无则填 N/A]

---

## 验证范围

- 规格版本：`spec.md`（[版本/日期]）
- 验证对应 AC 列表：[AC-001, AC-002, AC-003, AC-004]
- 测试命令最后执行时间：

---

## 逐条验证结果

| AC | 类型 | 命令 | 退出码 | 结论 |
|---|---|---|---|---|
| AC-001 | unit | `[命令]` | | 待验证 |
| AC-001 | integration | `[命令]` | | 待验证 |
| AC-002 | e2e | `[命令]` | | 待验证 |
| AC-003 | unit | `[命令]` | | 待验证 |
| AC-004 | integration | `[命令]` | | 待验证 |

---

## 截图 / 录屏证据（如有）

| 类型 | 场景 | 文件 | 覆盖 AC |
|---|---|---|---|
| screenshot | [场景描述] | [文件路径] | AC-001 |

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
