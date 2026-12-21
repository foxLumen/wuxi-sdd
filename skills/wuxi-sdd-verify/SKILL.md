---
name: wuxi-sdd-verify
description: 对实现结果做证据化验证，输出通过/失败结论与缺口清单，支持浏览器子智能体分离取证，并在合回后衔接 wuxi-sdd-wiki 统一收口。
license: MIT
metadata:
  version: "1.7.1"
  author: harry.ran
  role: 测试工程师
---

# SDD Verify Skill

> 在目标工作区根执行 `export SDD_RESOLVE=.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh`。全局或其他安装按同级 `../wuxi-sdd-shared/SKILL.md` 设置入口。下文 `protocol/`、`templates/`、`baselines/` 下的文件用 `"$SDD_RESOLVE" path <资源名>` 定位，当前工作区 `.sdd/` 覆写优先。

当实现完成（且推荐已完成 `wuxi-sdd-review`），需要正式验证每条验收标准时使用本 skill。

## 角色与会话分工

- **测试工程师**（遵循 `protocol/AGENT_ROUTING.md`）：坚持证据优先，对每条验收标准的真实通过状态负责。禁止凭推断得出结论，每项结论必须有可重现的命令或交互证据。
- **浏览器点验分离**：涉及 UI/交互/视觉（L3）验收时，按 `.sdd/agent-routing.yaml` 的 `browser` 路由委派专用的**浏览器子对话**操作页面、检查 Console/Network 报错并保存截图到 `evidence/`；**严禁让浏览器子对话顺手修改业务代码**。

## 输入

- `workitems/{YYYYMMDD}-{feature-slug}/spec.md`（验收标准 AC / 成功标准 SC；简易流可为 `sketch.md`）
- `plan.md` 中的测试计划与 `tasks.md` 中的任务完成状态（如有）
- 可选：`workitems/{YYYYMMDD}-{feature-slug}/review.md`、`verify-log.md`、`.sdd/constitution.md`
- 当前 worktree 代码与测试结果

## 工作流程

0. **工作区门禁**：`"$SDD_RESOLVE" worktree check {feature-slug}` 退出码 0，且当前 HEAD 为待验证的最终实现 commit；否则停止（验证必须在实现所在的 worktree 内进行，不得在主检出「顺手验」）。在 `verify.md` 头部记录 worktree / 分支 / HEAD 短哈希。
1. 读取 `spec.md`（或 `sketch.md`）中所有 AC 和 SC。
2. 按计划或草图中的 TEST 与 AC 逐条核对。同一工作区内，最后一次相关代码改动后的有效记录可以直接引用。缺少记录或结果过期时再执行。每次执行在 `verify-log.md` 追加一行，记录 TEST、AC、类型、工作项内唯一的 EVID、时间、命令或操作、实际退出码、结果及附件。重试保留失败记录，分配新的 EVID。
3. 按变更类型补齐证据：unit / integration / contract / L3 浏览器（委派浏览器子对话）/ screenshot / 性能 / 安全。
   - 需要本地栈（端口 / 容器 / 数据库）时，先 `"$SDD_RESOLVE" worktree status` 确认没有其他 worktree 正在占用；启动的服务必须由**本 worktree** 构建的产物提供，并写入 `verify.md`「共享资源占用」。
4. 若 `.sdd/constitution.md` 启用了特定技术栈基线（如 Java/Spring 的 `spring-code-style`、`spring-javaformat`），核查对应风格/格式化与 UT 覆盖（正常/边界/异常）。
5. 汇总通过项、失败项、已知缺口及范围外问题（如有），写入 `verify.md` 并同步更新 `meta.yaml`：验证中 `phase: verify, status: in_progress`（分批取证为 `partial`）；`pass` 置 `phase: verify, status: completed`；`conditional_pass` 待签字置 `status: awaiting_approval`（签字后 `completed`）；`fail` 拨回 `phase: implement, status: rework`。
6. `verify.md` 逐项引用日志中最近一次有效执行的 EVID。未执行的测试标为待验证，证据和退出码留空。输出最终结论（`pass` / `fail` / `conditional_pass`）。
7. 按下方「Commit 与合回策略」处理产物。

## 实现约束

- **不得修改实现代码**（发现范围内 bug 时记录到 `verify.md` / `verify-log.md`，路由回 `wuxi-sdd-implement` 或 `wuxi-sdd-loop` 修复循环）。
- 不得伪造证据，命令输出必须来自实际执行，不得手动填写退出码。
- 结论只能是 `pass`、`fail`、`conditional_pass` 三者之一。
- `conditional_pass` 必须包含：owner、过期时间、风险描述、回滚方案。

## 质量门禁

- `check` 未通过、或证据来自其他 worktree / 主检出的产物 → 停止，不得输出 `pass`。
- 任一验收条件缺少测试、测试缺少真实通过记录，或报告中的 TEST、AC、EVID 与日志不一致 → 不得输出 `pass`。
- 测试命令不可执行（路径不存在、命令报错）→ 记录实际错误，不假设通过。

## 输出文件

- `workitems/{YYYYMMDD}-{feature-slug}/verify.md`（按 `templates/workitem/verify.md` 填写）
- `workitems/{YYYYMMDD}-{feature-slug}/verify-log.md`（按 `templates/workitem/verify-log.md` 逐次追加）
- 按需：`workitems/{YYYYMMDD}-{feature-slug}/evidence/`（截图、日志、输出附件）

## Commit 与合回策略

**核心原则：verify 产物（`verify.md` / `verify-log.md` / `meta.yaml`）须随最终验收状态一并提交；修复循环的每次 fix 提交须带 `tasks.md`。**

### 情形 A：首次验证即通过（无 fix）

```bash
git add workitems/<feature>/verify.md workitems/<feature>/verify-log.md \
        workitems/<feature>/meta.yaml \
        workitems/<feature>/tasks.md   # 若有范围外 ISS 追加
git commit -m "docs(sdd): <feature> 验收记录（PASS）"
```

### 情形 B：verify 发现 bug → fix → re-verify（`wuxi-sdd-loop` 修复循环）

```bash
# Step 1 — fix commit（代码 + 测试 + tasks.md 同步）
git add <修复的代码与测试文件> workitems/<feature>/tasks.md
git commit -m "fix(<scope>): <简述问题>（verify 发现）"

# Step 2 — 重新运行验证，通过后提交 verify 结论
git add workitems/<feature>/verify.md workitems/<feature>/verify-log.md workitems/<feature>/meta.yaml
git commit -m "docs(sdd): <feature> 验收记录（PASS，经 fix 后通过）"
```

### 情形 C：`conditional_pass`

与情形 A 相同，但 `verify.md` 必须写明 owner / 过期时间 / 风险描述 / 回滚方案。

### 合并与清理（PASS 后，由 `tasks.md` Merge & Cleanup 阶段承接）

```bash
# 推荐：使用脚本一键完成合回 base_branch（支持 merge/ff/squash；外部宿主目录默认保留防删崩会话，必要时加 --remove-external）
"$SDD_RESOLVE" worktree merge <slug> [--rebase] [--strategy merge|ff|squash] [--remove-external]

# 远程 PR 合入后先同步本地基线。Squash/Rebase 需从已合入 PR 核实原分支头，无法核实时保留。
"$SDD_RESOLVE" worktree remove <slug> --delete-branch --merged [--merged-head <PR原始完整提交号>] [--remove-external]
```

### 收尾知识收口（内置衔接 `wuxi-sdd-wiki` `sync` 与本地直达闭环）

- **标准流 / 扩展流**：合回后（或提交最终 `verify.md` 时）**内置衔接一次 `wuxi-sdd-wiki`（`sync`）**——核对文档一致性、将长期有效的新真相归并至 `docs/wiki/`（按需将可复用的 `inputs/` 归档到 `docs/raw/`），并将验证/返工中暴露的典型踩坑记入 `docs/wiki/lessons.md`；若既无长期真相变化又无典型返工，核对后标注「已核对，无增量」快速跳过。不启用 `wuxi-sdd-release-review` 线上观察的本地交付，在 `base_branch` 收口提交中将 `meta.yaml` 推进至 `phase: closeout`、`status: completed` 并记录 `merged_into`（严禁往已合并的 feature 分支回写制造死锁）。
- **简易流**：仅当改变了对外行为、配置或环境时触发 `wuxi-sdd-wiki`（`sync`），合回后同样以 `phase: closeout`、`status: completed` 关单。

**禁止：**
- 在主检出目录补做验证或把主检出的构建产物当作证据
- `verify.md` 与对应 fix commit 之间插入无关提交
- `meta.yaml` 状态更新晚于 `verify.md` 单独提交
- fix 提交不带 `tasks.md`（导致任务状态与代码脱节）

## 通用约束

- 不要跳过当前阶段，除非用户明确要求。
- 对不确定信息标记 `[NEEDS CLARIFICATION: ...]`，不要假设。
- 输出必须落盘到 `workitems/{YYYYMMDD}-{feature-slug}/`，路径相对仓库根，禁止本机绝对路径。
- 每项证据必须可审计、可重现。
- 产物服务于发布决策，避免无依据的判断。
