# 验证日志: [FEATURE NAME]

**Feature**: `{feature-slug}`
**Worktree / Branch**: `.worktrees/{feature-slug}` · `feat/{feature-slug}`

> 用于 `wuxi-sdd-loop` / `wuxi-sdd-verify` 记录每轮验证命令、退出码、修复循环轨迹及范围外问题隔离登记。

---

## 验证轮次记录

### Round 1 — [YYYY-MM-DD HH:mm]

- **范围**：`[AC-xxx / V-xxx / 修复 AC]`
- **环境与产物来源**：`[本地/测试栈，确认来自当前 worktree]`
- **执行命令与结果**：

| EVID-ID | 层级 | 命令 / 手段 | 退出码 | 结果 | 备注 / 附件 |
|---|---|---|---|---|---|
| EVID-001 | L1/L2 | `[命令]` | 0 | pass | |
| EVID-002 | L3 | `[浏览器点验/接口断言]` | 0 | pass | `evidence/...` |

- **失败根因与修复摘要**（有失败时填写）：
- **本轮提交**：`[commit hash 或待确认]`

---

## 范围外 / 历史问题（本次不修改）

| ID | 发现命令 | 现象 | 建议归属 | 状态 |
|---|---|---|---|---|
| ISS-001 | `[命令]` | `[现象摘要]` | `[建议归属模块/workitem]` | open |

---

## 后续建议

- [可选改进 / 待排期 E2E / Wiki 归并提醒]
