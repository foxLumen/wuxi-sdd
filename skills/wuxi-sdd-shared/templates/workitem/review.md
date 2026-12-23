# 代码审查报告: [FEATURE NAME]

**Feature**: `{feature-slug}`
**审查日期**: [DATE]
**Worktree / Branch**: `.worktrees/{feature-slug}` · `feat/{feature-slug}` @ `[HEAD 短哈希]`
**审查模式**: `independent-subagent`（新鲜只读上下文）| `independent-human`（独立人工评审）| `self-review (degraded)`
**基线对照**: `git diff {base_branch}...HEAD`

---

## 审查结论

**[ ] approve　　[ ] request_changes　　[ ] comment**

- P0（阻塞，必须修复）：`[n]` 条
- P1（建议修复）：`[n]` 条
- P2（备注/待办）：`[n]` 条

---

## 7 维度核查清单

- [ ] **规格覆盖**：目标 FR/AC 与异常路径均已覆盖
- [ ] **范围守纪**：所有改动在 `plan.md` File Map（或 `sketch.md`）内，无范围外顺手改动
- [ ] **正确性与边界**：空值、并发、幂等、事务、资源释放无明显缺陷
- [ ] **安全与合规**：鉴权/校验完备，无明文密钥与本机绝对路径
- [ ] **单测有效性**：覆盖正常/边界/异常，无过度 mock、无跳过或弱化既有测试
- [ ] **宪章与基线**：符合 `.sdd/constitution.md` 及启用的技术栈基线
- [ ] **文档与 Wiki**：契约/业务规则变动已同步或标记合入后执行 `wuxi-sdd-wiki`

---

## 问题清单

| ID | 严重度 | 维度 | 位置（`文件:行号`） | 问题描述 | 修改建议 | 状态 |
|---|---|---|---|---|---|---|
| RV-001 | P0\|P1\|P2 | 正确性\|测试\|范围\|安全\|... | `src/...:42` | | | open\|resolved |

---

## 测试有效性审计摘要

- 新增/更新测试文件：
- 覆盖评估（正常 / 边界 / 异常）：
- 发现的薄弱断言或过度 mock（无则填「无」）：

---

## 文档 / Wiki 联动建议

- 是否需要同步 `docs/wiki/`：[是（涉及页面：...）/ 否]
- 范围外技术债（按需转记 `tasks.md` 或 `sketch.md`）：
