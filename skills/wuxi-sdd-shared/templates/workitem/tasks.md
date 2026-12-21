# Tasks: [FEATURE NAME]

**Feature**: `{feature-slug}`
**Input**: `workitems/{YYYYMMDD}-{feature-slug}/spec.md` + `workitems/{YYYYMMDD}-{feature-slug}/plan.md`

> **格式**: `[T-xxx] [P?] [US?] 描述 → 文件路径（完成标准）`
> - `[P]` = 可并行（不同文件，无直接依赖）
> - `[US1]` = 所属用户故事
> - 每个任务包含文件路径和完成标准，粒度以一个 session 可完成为宜
> - 测试任务必须先于对应实现任务（TDD）

---

## Phase 0: Workspace（串行，阻塞一切代码改动）

在目标工作区根运行以下命令。默认使用项目入口。全局安装先设置 `export SDD_RESOLVE="$HOME/.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh"`，独立安装用 `export SDD_RESOLVE=.sdd/scripts/sdd-resolve.sh`。其他安装按共享技能说明选择同级入口。

- [ ] T-000 CLI 建区用 `"${SDD_RESOLVE:-.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh}" worktree create {feature-slug}`，Antigravity 托管时先在宿主建区，再在其中执行 `"${SDD_RESOLVE:-.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh}" worktree adopt {feature-slug}` → 独立 worktree `.worktrees/{feature-slug}` + 分支 `feat/{feature-slug}`；`meta.yaml` 写入 `base_branch` / `feature_branch` / `worktree`
- [ ] T-001 在 worktree 内 `"${SDD_RESOLVE:-.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh}" worktree check {feature-slug}` 退出码 0；未跟踪本地文件（`SDD_WORKTREE_SYNC`）已同步

**Checkpoint ✓**: 后续所有任务在该 worktree 内执行；主检出目录不再被本 feature 触碰。

---

## Phase 1: Setup（串行）

**目的**: 项目初始化、目录结构、依赖、基础配置。

- [ ] T-002 创建或更新项目目录结构（按 plan 文件清单）
- [ ] T-003 初始化依赖 / 配置文件
- [ ] T-004 [P] 配置代码风格 / 格式化 / 测试基线（按 `.sdd/constitution.md` 启用的基线）

**Checkpoint ✓**: 项目可正常构建，基础配置就位。

---

## Phase 2: Foundational（串行，阻塞所有 User Story）

**目的**: 所有用户故事前必须完成的核心基础设施。

> ⚠️ 此阶段未完成前，不得启动任何 User Story Phase。

- [ ] T-010 建立核心领域模型 / 基础抽象 → `src/...`
- [ ] T-011 [P] 建立持久化 / Repository / 数据库迁移 → `src/...`
- [ ] T-012 [P] 建立 API 路由 / 中间件 / 客户端 → `src/...`
- [ ] T-013 实现统一错误处理（含错误码、日志格式）→ `src/...`
- [ ] T-014 实现幂等 / 并发保护（如 plan 中声明需要）→ `src/...`

**Checkpoint ✓**: 基础设施就绪，所有 User Story 可独立启动。

---

## Phase 3: User Story 1 - [标题] (Priority: P1)

> 可与其他 User Story Phase 并行，前提是无文件冲突（轻量共享 worktree 或独立子 worktree）。
> 子智能体提示词：`subagent-prompts/phase-3.md`（并行模式时）

**目标**: [该故事交付的业务价值]
**独立测试**: [如何独立验证，不依赖其他故事]

### 测试任务（先于实现执行）

- [ ] T-100 [P] [US1] 为 [行为] 添加单元测试和集成测试 → `tests/...`（覆盖 AC-001，预期先失败）
- [ ] T-101 [P] [US1] 为 [关键流程] 添加端到端测试 → `tests/...`（覆盖 AC-002，预期先失败）

### 实现任务

- [ ] T-102 [P] [US1] 创建/更新 [实体] → `src/...`
- [ ] T-103 [US1] 实现 [Service] → `src/...`
- [ ] T-104 [US1] 实现 [API/Handler] → `src/...`
- [ ] T-105 [US1] 添加参数校验和错误处理
- [ ] T-106 [US1] 运行测试，验证 AC-001、AC-002 通过

**Checkpoint ✓**: US1 可独立验证通过，AC-001、AC-002 有测试证据。

---

## Phase 4: User Story 2 - [标题] (Priority: P2)

> 可与 Phase 3 并行（如无文件冲突）。
> 子智能体提示词：`subagent-prompts/phase-4.md`（并行模式时）

**目标**: [该故事交付的业务价值]
**独立测试**: [如何独立验证]

- [ ] T-200 [P] [US2] 为 [行为] 添加正常与异常场景测试 → `tests/...`（覆盖 AC-003、AC-004，预期先失败）
- [ ] T-201 [US2] 实现 [Service/API/UI] → `src/...`
- [ ] T-202 [US2] 与 US1 组件集成（如需要）
- [ ] T-203 [US2] 运行测试，验证 AC-003、AC-004 通过

**Checkpoint ✓**: US1 + US2 均可独立验证通过。

---

## Phase 5: Polish, Review & Verify Prep（串行）

- [ ] T-900 [P] 文档与变更核对（README、API 文档、或预检查待同步至 `docs/wiki/` 的新真相）
- [ ] T-901 运行全量回归测试与宪章启用的风格/格式化检查
- [ ] T-902 代码整理（消除临时实现）
- [ ] T-903 执行独立代码审查 `wuxi-sdd-review`（新鲜上下文、只读子对话，解决所有 P0 审查意见）

**Checkpoint ✓**: 全量测试通过、审查通过，可进入 `wuxi-sdd-verify`。

---

## Phase 6: Merge & Cleanup（串行，verify 通过后）

- [ ] T-990 合前确认（如有基线更新先 `"${SDD_RESOLVE:-.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh}" worktree rebase {feature-slug}` 并重跑回归）；确认 `verify.md` 与 `meta.yaml` 已提交
- [ ] T-991 本地合回：`"${SDD_RESOLVE:-.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh}" worktree merge {feature-slug} [--strategy merge|ff|squash]`。远程 PR 合入后先同步基线，按工作区协议核对原分支头后再清理，存在新增提交时保留工作区
- [ ] T-992 执行统一知识收口 `wuxi-sdd-wiki`（`sync`）：核对文档一致性、将长期有效新真相归并到 `docs/wiki/`（按需将可跨需求复用的 `inputs/` 归档到 `docs/raw/`），并将本次三振/Review P0/典型返工记入 `docs/wiki/lessons.md`（若均无增量则记录「已核对，无增量」）

**Checkpoint ✓**：核实基线已包含代码与 SDD 产物，记录合入提交和 `"${SDD_RESOLVE:-.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh}" worktree status` 结果。工作区已清理，或已记录保留路径、原因和后续安排（外部宿主、忽略文件、`--keep-worktree` 或用户要求）均可验收。状态不明时保留待核对，不得强删。

---

## 依赖与执行顺序

```text
Phase 0 (worktree) → Phase 1 (串行) → Phase 2 (串行) → Phase 3 & Phase 4 (可并行) → Phase 5 (串行 + Review) → Verify → Phase 6 (合并清理)

并行条件：Phase 3 和 Phase 4 的目标文件集合无交集；共享 worktree 并行时子智能体禁止改 tasks.md 或执行 git 写操作；需独立构建时切子 worktree（--base feat/{feature-slug}）。
TDD 规则：测试任务必须先于对应实现任务执行。
提交节奏：每个任务或 Checkpoint 后由主对话在 feature 分支同步提交代码与 tasks.md。
```

## 并行冲突检查

| Phase | 目标文件列表 | 与其他 Phase 冲突？ |
|---|---|---|
| Phase 3 | [file1, file2, ...] | 否 |
| Phase 4 | [file3, file4, ...] | 否 |

## 待处理区块（实现与验证中发现的范围外问题）

- [ ] [发现的问题或后续优化，含来源任务/ISS ID]
