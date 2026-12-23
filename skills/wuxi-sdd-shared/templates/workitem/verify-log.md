# 验证日志: [FEATURE NAME]

**Feature**: `{feature-slug}`
**Worktree / Branch**: `.worktrees/{feature-slug}` · `feat/{feature-slug}`

每次执行追加一行。重跑时保留原 TEST 和 AC，另分配一个 EVID。性能实验一次命令采集多轮时，在附件列写明文件与对应轮次，逐轮数据带回该 EVID。

---

## 验证轮次记录

### Round 1 — [YYYY-MM-DD HH:mm]

- **范围**：`[AC-xxx / V-xxx / 修复 AC]`
- **环境与产物来源**：`[本地/测试栈，确认来自当前 worktree]`

下表为编号示例。只保留实际执行的检查，按运行顺序填写。

| TEST-ID | AC | 类型 | EVID-ID | 执行时间 | 命令或操作 | 退出码 | 实测结果或附件 | 结论 |
|---|---|---|---|---|---|---|---|---|
| TEST-001 | AC-001 | unit | EVID-001 | [时间] | `[命令]` | | | |
| TEST-002 | AC-001 | integration | EVID-002 | [时间] | `[命令]` | | | |
| TEST-003 | AC-002 | e2e | EVID-003 | [时间] | `[命令]` | | `evidence/...` | |
| TEST-004 | AC-003 | unit | EVID-004 | [时间] | `[命令]` | | | |
| TEST-005 | AC-004 | integration | EVID-005 | [时间] | `[命令]` | | | |

<!-- 意外异常按 templates/workitem/reproduction.md 记录首次现场或引用已有问题节。复现时写明条件变化、命中数与尝试数，未执行不分配 EVID。 -->
- **排查与修复**（出现异常时填写）：[假设、观测与反证、已确认原因或待查项、采取的措施和复测结果]
- **本轮提交**：`[commit hash 或待确认]`

---

## 范围外 / 历史问题（本次不修改）

| ID | 发现命令 | 现象 | 建议归属 | 状态 |
|---|---|---|---|---|
| ISS-001 | `[命令]` | `[现象摘要]` | `[建议归属模块/workitem]` | open |

---

## 后续建议

- [可选改进 / 待排期 E2E / Wiki 归并提醒]
