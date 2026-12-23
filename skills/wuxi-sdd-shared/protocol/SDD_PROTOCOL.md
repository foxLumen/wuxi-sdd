# SDD Protocol

This file is the platform-neutral contract for SDD work. Codex skills, Claude Code
skills, Cursor rules, Antigravity skills, and other agents should all preserve this artifact model.

Run commands from the target worktree root. Set `SDD_RESOLVE` to the resolver in the loaded shared skill (default project install: `export SDD_RESOLVE=.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh`). Use `"$SDD_RESOLVE" path <resource>` to locate individual files, with project overrides taking precedence.

## Core Rule

A work item is complete only when every requirement can be traced through:

```text
FR -> AC -> PLAN -> T -> TEST -> REVIEW -> EVID -> RELEASE -> OBSERVE
```

If any required link for the selected tier is missing, the result is not releasable.
Agents may use different tools, but they must produce the same IDs, state transitions, and evidence.

## Routing & Risk Policy（规划路径与风险分流）

按阶段定位章节，同一工作项内沿用已核实的结论。起步读本节，执行时查当前阶段门禁，验收时查适用的 Verification Matrix 和 Evidence Rules，合并前核对「合并前提」。仅在路由、隔离或专项条件触发时展开对应细则。

规划只看「还有哪些决定要做」，验证和审查只看「做错了有什么后果」。文件清单用于核对范围与并行冲突，工期用于排期，两者都不决定规划路径。

### 1. 边界与规划路径（沿用 `lane`）

| 路径 / `lane` | 何时采用 | 最少产物与节奏 |
|---|---|---|
| **免建项微改（L0）** | 纯错别字、注释或局部格式调整，确认不改变行为、契约或执行指令，且用户与项目均未要求建项 | 免建 `workitems/` 文档与状态机流程；按仓库常规 git 纪律与基础检查完成 |
| **简易流（`sketch-implement`）** | 目标明确，可复用现有做法，无新设计取舍（不限文件数） | `meta.yaml` + `sketch.md`。非只读规划模式、低风险无歧义且用户已显式要求实施时，草图达标可直接实施，不重复确认。审查和验收仍按下表及项目策略执行 |
| **标准流（`standard`）** | 要定义业务规则、比较方案或协调模块职责与任务依赖 | `meta.yaml` + `spec.md` + `plan.md` + `tasks.md` |
| **扩展流（`extended`）** | 要设计跨独立发布方兼容、分阶段迁移或重大架构变更 | 标准流 + `data-model.md` / `contracts/` + `wuxi-sdd-analyze` + 强制 `wuxi-sdd-review` & `wuxi-sdd-verify` |

- **L0 边界**：L0 只免除建立 SDD 工作项与文档流程，不绕过项目分支保护、并行工作区纪律或授权要求。已有工作项范围内的微改归入原项。修改技能正文、规则或配置可能改变执行行为，不能凭 `.md` 后缀判微改；实施中发现行为变化立即暂停并重新分流。
- **动态调整**：出现新的设计取舍时回到受影响的规划阶段调整 `lane`；仅在批准范围内增减文件只更新清单；超出批准范围先走 `wuxi-sdd-change-control`。

### 2. 风险与审查/验收矩阵（沿用 `meta.yaml.risk_level`）

命中多项取最高风险，合并下方 Verification Matrix 与项目要求的所有适用检查：

| 规划路径 | 低风险 `low` | 中风险 `medium` | 高风险 `high` |
|---|---|---|---|
| **简易流（`sketch-implement`）** | 草图内验证（`AC → TEST → EVID`） | 正式验证（`verify.md`） | 独立审查 + 正式验证 |
| **标准流（`standard`）** | 正式验证 | 正式验证（推荐独立审查） | 独立审查 + 正式验证 |
| **扩展流（`extended`）** | 独立审查 + 正式验证 | 独立审查 + 正式验证 | 独立审查 + 正式验证 |

- **`low`**：不改变逻辑、契约、权限或持久化数据的文案替换与局部可逆调整。
- **`medium`**：布局或交互变化、业务逻辑/对外接口/统计口径变化（补视口截图、关键操作点验、边界与相邻路径回归或契约测试；涉及历史对账时用固定样本独立复算）。
- **`high`**：权限/鉴权/租户隔离（正反例实测）、资金/账务（重复请求与异常回退）、难恢复的数据写入或迁移（试运行与恢复验证）、性能优化/回退修复/量化收益（全程走 `protocol/PERFORMANCE.md`），或用户/项目标记高风险。仅触及性能敏感路径时做前后测量。

### 3. 事前六问与事后完整变更复核

写草图或规格时由当前 Agent 内部核对以下 6 问，**只写影响分流的理由，不逐题填表或另开会话**；遇未知先只读查证，不能默认无风险，仅向用户确认仍影响范围、风险或验收的关键歧义：

1. 要定义新规则、比较方案或协调模块依赖吗？（`yes` → 至少 `standard`）
2. 要协调独立发布方兼容、分阶段迁移或重大架构取舍吗？（`yes` → `extended`）
3. 会改变权限、鉴权、安全或租户隔离边界吗？（`yes` → `risk_level: high`）
4. 涉及资金、账务或难恢复的数据写入/迁移吗？（`yes` → `risk_level: high`）
5. 目标是性能优化、修复性能回退或宣称量化收益吗？（`yes` → `risk_level: high` + `protocol/PERFORMANCE.md`，改动前测基线）
6. 会改变可观察业务逻辑、接口契约、统计口径或交互布局吗？（`yes` → 至少 `risk_level: medium`）

**验收前核对完整变更，合并前确认没有新增差异**：按 `git diff <base_branch>...HEAD` 核对已提交改动，并同步核查暂存、未暂存与未跟踪文件（覆盖新增、删除与重命名前后路径），对照批准范围复核第 3–6 问。越界先停下走变更控制；仅风险上升时按上表补审查与验证，不强制补设计文档。L0 同样核对实际差异，误判立即重新分流。

### 4. 审查策略与兼容优先级

- 所有入口先读取当前项目 `.sdd/agent-routing.yaml`（如有），按本节确定生效策略。新安装默认 `policies.review_policy: risk`。下文的 `always` 均含旧键生效的情形。
- 当 `policies.review_policy: always` 或 `policies.require_independent_review: true` 时，强制独立审查及正式验证。两键同时存在且冲突时取严，升级不覆盖项目配置。其余情形（含仅设旧键 `false` 或均缺失）按矩阵及专项要求执行，不能关闭扩展流、高风险或专项必审。
- **草图内验收**仅限 `sketch-implement` + `low`、首次验收通过、无强制审查或正式验收要求。用户要求完整闭环、启用发布审查或发生验收失败均走正式验证。仅调用 Loop 不自动加重验收。
- 旧工作项缺失 `risk_level` 时按实际变更补判并保留既有约束，不批量改写历史工作项。
- 强制独立审查必须由新鲜只读会话或独立人工评审完成；降级自审（`self-review (degraded)`）须显式标注，缺少必要独立结论时不得合并。

### 5. 合并前提

调用 `worktree merge` 或批准 PR 前由执行者核对，工作区检查成功不能代替验收。

- 合回须已获授权、`open_questions: 0` 且本项无阻塞。草图内验收须 `phase: implement, status: completed` 且所有 AC 均有有效通过证据。正式验收须已完成 `verify`，`verify.md` 为 `pass` 或已签字的 `conditional_pass`。需发布审批时先完成 `release` 并取得 `release.md` 放行。
- 必审项须有覆盖最终改动的独立 `review.md` 结论 `approve`。核对合入范围，修复或变基影响审查或验证结论时先补审、补测受影响部分。
- `blocked`、`paused`、`rework`、`awaiting_approval`、验收失败或缺少必要结论时停止，保留工作区，不合并、不关单。

## Standard IDs

| Prefix | Meaning | Required Location |
|---|---|---|
| `FR-xxx` | Functional requirement | `spec.md` |
| `NFR-xxx` | Non-functional requirement | `spec.md` |
| `AC-xxx` | Acceptance criterion | `spec.md` or `sketch.md` |
| `PLAN-xxx` | Technical plan item | `plan.md` |
| `T-xxx` | Implementation or verification task | `tasks.md` |
| `TEST-xxx` | Test case or check | `plan.md` or `sketch.md`, `verify-log.md`, `verify.md` |
| `EVID-xxx` | Evidence record | `sketch.md`, `verify.md` or `verify-log.md` |
| `ISS-xxx` | Out-of-scope or historical issue (record only) | `sketch.md`, `verify.md` or `verify-log.md` (optional follow-up in `tasks.md`) |
| `RISK-xxx` | Risk or release concern | `clarify.md`, `release.md` |
| `CR-xxx` | Change request | `meta.yaml`, changed artifacts |
| `SRC-xxx` | External/raw input source record | `inputs/SOURCES.md`, `docs/raw/INDEX.md` |

Work item identity:

- Directory: `workitems/{YYYYMMDD}-{feature-slug}/` (creation date + stable slug; consumer repos with an existing prefix such as `FEAT-` may preserve it).
- `Workitem-ID`: `{YYYYMMDD}-{HHmmss}-{SSS}-{uuuuuu}` (creation instant to the microsecond, globally unique), written to `meta.yaml` and, when present, `spec.md`.
- Branch / worktree: `base_branch`, `feature_branch`, `worktree_name`, `worktree` (repo-relative or vendor-neutral `@sibling/...` / `@home/...` / `@external/...`) in `meta.yaml` (see `WORKSPACE_ISOLATION.md`).

## State Machine（正交双层状态机：`phase × status`）

`meta.yaml` uses two **orthogonal** snake_case dimensions:

1. **`phase`（宏观交付阶段 — Where，12 个纯阶段名，按三档流裁剪）**：
   ```text
   sketch -> specify -> clarify -> plan -> tasks -> analyze -> implement -> review -> verify -> release -> observe -> closeout
   ```
   - `sketch-implement`: `sketch -> implement -> [review] -> [verify] -> closeout`（按上文矩阵和生效策略启用可选阶段，需上线时在正式验证后追加 `release -> observe`）
   - `standard`: `specify -> [clarify] -> plan -> tasks -> implement -> [review] -> verify -> [release -> observe] -> closeout`
   - `extended`: `specify -> [clarify] -> plan -> tasks -> analyze -> implement -> review -> verify -> [release -> observe] -> closeout`
   - `[review]` is required whenever the effective policy, risk matrix or project rules require independent review. `closeout` + `completed` closes the item (legacy `phase: done` remains readable).

2. **`status`（阶段内通用生命周期小状态机 — How，9 个正交状态，对任意 `phase` 通用）**：

| `status` | 通用语义（适用于任意 `phase`） |
|---|---|
| `pending` | 刚切入本阶段，尚未产出实质内容 |
| `draft` | 初稿/骨架已落盘，尚未深化细节或未过自检 |
| `in_progress` | 本阶段正在活跃执行中（含 `observe` 观察窗持续监控） |
| `partial` | 已完成明确子集并阶段性落盘，本阶段仍有已知剩余项未完 |
| `paused` | 主动中断/会话挂起（无硬阻塞，随时可恢复 `in_progress`） |
| `blocked` | 被动硬阻塞（`open_questions > 0`、`blocked_by` 依赖、环境缺失或三振止损） |
| `awaiting_approval` | 本阶段产物已就绪，停在人机门禁等待用户审阅/拍板 |
| `rework` | 联检 `No-Go` / 审查 `request_changes` / 验证 `fail` / 观察 `rollback` / `CR-xxx` 变更失效，须返工修订 |
| `completed` | 本阶段门禁全部达标，准许流转至下一 `phase`（`closeout` + `completed` = 全单闭环） |

### Cross-Phase Transition Rules（跨阶段流转铁律）

1. **单阶段完成门禁**：仅当当前 `phase` 达到 `status: completed` 时，才允许推进到下一顺位 `phase`（新 `phase` 置为 `pending` 或 `in_progress`）。严禁在 `draft` / `partial` / `awaiting_approval` / `rework` / `blocked` 时跨阶段偷跑。
2. **批量预起草定位铁律**：若在规划期一次性预起草多份草案（如同时生成 `spec.md`、`plan.md`、`tasks.md`），`meta.yaml.phase` 必须停留在**首个尚未达到 `completed` 的阶段**（如 `phase: plan, status: partial`），不得虚报下游阶段。
3. **打回与回滚拨回铁律**：检验类阶段（`analyze` / `review` / `verify` / `release` / `observe`）或 `wuxi-sdd-change-control`（`CR-xxx`）判定需修正上游时，先在对应文档完整留痕（回滚须同时登记 `docs/wiki/lessons.md` 高危 `candidate`），随即将 `meta.yaml` 拨回需要动刀的目标上游 `phase` 并置 `status: rework`。

### Required Per-Phase Completion Gates（各阶段达 `completed` 的门禁）

- `sketch` / `specify`: each `FR/NFR` has at least one `AC` (or `sketch.md` defines clear scope for `sketch-implement`), `open_questions: 0` (else `status: blocked` and enter `clarify`), `inputs/` frozen when external docs exist, and `meta.yaml` records valid worktree isolation fields.
- `clarify`: all blocking `[NEEDS CLARIFICATION]` resolved (`open_questions: 0`) and logged in `clarify.md`.
- `plan`: each `AC` maps to at least one `PLAN` item and test strategy; `extended` lane includes `data-model.md`/`contracts/` and required `docs/raw/` snapshots (no bare URLs).
- `tasks`: each `PLAN` item maps to executable TDD tasks with file paths and completion criteria.
- `analyze`（`extended` 必做 / `standard` 可选）: `analysis.md` verdict is `Go` or `Conditional Go` with user approval at `awaiting_approval`.
- **Entering `phase: implement`（规划态退出硬门禁）**: MUST satisfy all three: (1) `"$SDD_RESOLVE" worktree check <slug>` exits 0; (2) all prior planning phases for the active `lane` reached `completed` (including `analyze` for `extended` and frozen snapshots for required raw inputs); (3) not in read-only Plan Mode, and user explicitly approved leaving planning (for `sketch-implement` + `risk_level: low` with zero ambiguity, an explicit user instruction authorizing direct implementation and verification satisfies this approval without an extra round-trip).
- `implement`: complete scoped work and applicable tests inside the feature worktree, then recheck the full diff. For sketch-only acceptance, record `AC -> TEST -> EVID` in `sketch.md` and commit it with `meta.yaml` and the change.
- `review`: apply the effective policy above. Require independent `approve` (0 P0 issues) in `review.md` for mandatory reviews. `request_changes` returns to `phase: implement, status: rework`.
- `verify`: for formal acceptance, validate each AC in the feature worktree per Evidence Rules. Commit `verify.md` with `meta.yaml`. `fail` returns to `phase: implement, status: rework`. Unsigned `conditional_pass` stays `awaiting_approval`.
- `release`（按需启用 `wuxi-sdd-release-review` 阶段一）: `release.md` pre-release gate outputs `approve` / signed-off `conditional_approve` with rollback & observability ready; commit before merging back to `base_branch`.
- `observe`（按需启用 `wuxi-sdd-release-review` 阶段二）: deployment recorded in `release.md`, smoke checks & observation window metrics match the observability criteria in `plan.md` or `release.md` (`stable` → `observe: completed`; `monitoring` → `observe: in_progress`; `rollback` → record recovery evidence + `lessons.md` high-severity `candidate`, set `observe: rework` and re-enter `implement: rework`).
- `closeout`: after the merge prerequisites above and actual merge, record `merged_into` on `base_branch`, never on the merged branch. For local delivery advance from completed `implement` (sketch evidence) or `verify` (formal evidence). Record workspace cleanup or retention and sync Wiki when applicable.

> **Legacy v0.6 Status Compatibility**: `specified`/`planned`/`tasked`/`verified`/`approved` → corresponding `phase` + `completed` (or `awaiting_approval`); `in_review` → `review + in_progress`; `ready_for_verify` → `verify + pending`; `deployed` → `observe + in_progress`; `released` → `closeout + completed`; `rolled_back` → `observe + rework`; `changed` → affected `phase + rework`.

## Workspace Isolation

One work item = one feature branch + one dedicated git worktree. `workitems/<feature_id>/`
is a documentation directory, not an isolation boundary. Full rules, multi-agent compatibility
(Antigravity / Orca / Codex / Pi / DeepSeek / Cursor / Claude), four-tuple decoupling
(`feature_id`, `feature_branch`, `worktree_name`, vendor-neutral `worktree` path),
split/merge procedures, exceptions, and helper script contract live in `WORKSPACE_ISOLATION.md`
(same directory). Agents must:

- Establish an isolated worktree before writing the first artifact (`create <slug>` in CLI flows, or host-created worktree + `adopt <slug>` in Antigravity / managed IDE flows; when Antigravity participates alongside Orca/Codex/Pi/DeepSeek, create in Antigravity first and `adopt` so all agents share the same Git worktree).
- Run `check [<slug>]` before the first implementation task and before verification.
- Never `git stash` / `checkout` / `switch` inside a shared checkout on behalf of a work item.
- Record `base_branch` / `feature_branch` / `worktree_name` / `worktree` in `meta.yaml`; `isolation_override` is reserved strictly for main-checkout doc/hotfix exemptions (never used as a workaround for an actual external worktree).

## Agent Routing & Session Topology

Main-session decision hub vs subagent execution, flat `agent` / `model` routing,
independent fresh-context read-only review, browser-vs-code separation, and failure escalation
rules are defined in `AGENT_ROUTING.md` (same directory). Platform-specific bindings live in
`.sdd/agent-routing.yaml`, never hardcoded in generic skills.

## Project Knowledge, Raw Inputs & Baselines

- **Dual-Layer Raw Materials (`docs/raw/` & `workitems/<id>/inputs/`)**: External/online inputs (Feishu/Notion/Wiki docs, PRDs, specs, PDFs, Office files, screenshots, logs) are governed by lifecycle scope:
  - **Project-level (`docs/raw/` + `docs/raw/INDEX.md`)**: Long-lived, cross-feature authoritative references (vendor API protocols, industry standards, legacy system docs). Managed via `wuxi-sdd-wiki` (`ingest`). Raw originals are read-only; distilled facts are consolidated into `docs/wiki/` with source links.
  - **Workitem-level (`workitems/<feature_id>/inputs/` + `inputs/SOURCES.md`)**: Feature- or fix-specific inputs (current PRD snapshot, Figma captures, sample sheets, bug logs). Captured once at Phase A entry (`wuxi-sdd-sketch` / `wuxi-sdd-specify` / `wuxi-sdd-loop`) inside the feature worktree. Downstream skills (`plan` / `tasks` / `implement` / `review` / `verify`) read frozen snapshots only; mid-flight external doc revisions must enter via `wuxi-sdd-change-control` (`CR-xxx`) rather than silent overwrite.
  - **Snapshot & Hygiene Rules**: Never store bare external URLs without a static Markdown snapshot + metadata (`source_url`, `fetched_at`, `source_version`) when readable; extract readable Markdown summaries for PDF/Office files; keep large binaries and sensitive data out of git (record metadata in `SOURCES.md` / `INDEX.md`, store local copies in `.gitignore` paths or external storage, sanitize before committing, and never write absolute machine paths).
- **Living Wiki (`wuxi-sdd-wiki`)**: Organizes current project truth inside `docs/wiki/` as `INDEX.md` (partitioned index without churn-prone dates) + `overview.md` (project scope, core business flow, and single-source business-to-tech mapping) + `lessons.md`, expanding on demand into flat two-level `business/` (rules, glossary, flows), `tech/` (topology, cross-cutting invariants, operations, pointers—never copying full schemas or API payloads), and `decisions/`. Keeps `docs/raw/` physically separate from `docs/wiki/` to prevent stale raw docs from polluting wiki search. Query existing project knowledge once per scope (layered by task size). Only standard/extended work bootstraps a missing Wiki at entry, including via Loop; sketch-only work skips initialization, and the first `sync` with confirmed scope/mapping progressively creates `overview.md`.
- **Closeout**: Merge shared `INDEX.md`/`overview.md`/`lessons.md` updates idempotently on the latest base branch only when lasting business rules, global mapping, cross-cutting tech invariants, operations, reusable lessons, or performance retrospectives change. Preserve release/rollback requirements. Skip routine changes without a knowledge delta.
- **Baselines**: `wuxi-sdd-shared/baselines/karpathy-workflow.md` applies to all projects by default. Language/framework baselines (e.g., `spring-code-style.md`, `spring-javaformat.md`) are opt-in and enabled via `.sdd/constitution.md`, never assumed blindly for non-matching stacks.
- **Diagrams**: Configured via `diagrams` in `.sdd/agent-routing.yaml` (all fields optional). Default to inline Mermaid (`default: mermaid`) inside `spec.md`, `plan.md`, `data-model.md`, and `docs/wiki/` (zero dependency, diff-friendly). When `diagrams.skill` is `auto` (default) or an explicit skill name and `diagrams.trigger` matches (`complex` by default: multi-swimlane collaboration, deployment topology, animated walkthroughs, review-grade visuals; or `always` / `manual`), collaborate with the matching installed diagram skill and save generated assets + source scripts under `workitems/<feature_id>/<output_dir>/` or `docs/wiki/<output_dir>/` (default `diagrams/`) using relative links. If `diagrams.skill` is `none` or no matching skill is installed, silently fall back to `diagrams.default` (Mermaid) — never a hard dependency.

## Path Conventions

All paths in artifacts, skills, and configuration are relative to the repository root
(`workitems/...`, `.sdd/...`, `.worktrees/...`, `docs/wiki/...`, `docs/raw/...`). Absolute machine paths
(`/Users/...`, `/home/...`, `~/...`) and user names are forbidden so the plugin and its artifacts
can be reused across projects and machines. Cross-repository references use sibling-relative paths
(`../<repo>/...`) or environment variables.

## Verification Matrix

Each work item must declare the minimum evidence by change type.

| Change Type | Required Evidence |
|---|---|
| Pure logic, parser, utility | Unit tests for normal, boundary, and error paths |
| API, service, repository, database | Unit tests plus integration or contract tests |
| UI behavior | Unit/component tests plus L3 browser/manual verification for critical flows (L4 E2E optional) |
| Visual layout, responsive UI, charts | Screenshots for declared viewports; visual diff if available |
| End-user workflow | L3/E2E evidence; recording when timing, animation, or multi-step interaction matters |
| Migration, data repair, batch job | Dry run, rollback or restore evidence, and sample output |
| Security, auth, permissions | Positive and negative authorization checks |
| Performance-sensitive path | Baseline and post-change measurement |
| Performance optimization, performance regression fix or claimed performance gain | Apply `protocol/PERFORMANCE.md` from planning through verify, including sketch and bug-fix flows. Require comparable runs, sanitized samples, independent correctness checks and a reproducible retrospective before pass. |
| Enabled stack baselines (per `.sdd/constitution.md`) | Corresponding style, format, lint, and static analysis checks |

Agents may add evidence but must not remove required evidence without recording an
approved risk in `release.md` or `verify.md`.

## Incident Context & Reproduction（异常现场与复现）

For chat-only, read-only A2 triage, stop before Phase A. Inspect existing material and return sanitized observations, uncertainty and next steps in chat. Skip worktree setup and checks, Wiki writes, input snapshots, work item updates and commits. Before any requested write or fix, start Phase A and establish isolation, including for existing work items. Treat chat notes as inputs only.

Capture the incident context first when receiving an anomaly report, investigating an intermittent issue, or hitting an unexpected regression. This applies to `sketch-implement`, A2 bug-fix/triage flows, and unexpected failures discovered during verification. For out-of-scope anomalies, append context next to the `ISS-xxx` entry without expanding fix scope.

- **Capture context first**: Record source, timestamp, environment and build/version, pre-trigger state, exact actions, expected behavior with rationale, actual symptoms, and impact in the issue section of the active sketch, spec, or verify log. Preserve volatile state before restarting, clearing caches, or changing config. Extract relevant fields from `templates/workitem/reproduction.md`; for cross-environment, intermittent, or multi-round investigations, consolidate into `evidence/reproduction.md` and link it from other artifacts. Performance regressions share data with the performance retrospective.
- **Separate sources from evidence**: User feedback, external screenshots, and alerts are inputs—cite `SRC-xxx` in `inputs/SOURCES.md` when needed. Assign `EVID-xxx` only to checks actually executed. Preserve original descriptions, append later hypotheses with supporting evidence, and mark unknowns explicitly. Sanitize logs, screenshots, commands, and samples to strip credentials, identities, raw business data, and absolute machine paths.
- **Narrow scope iteratively**: Reproduce with safe, restorable fixtures. Compare normal vs. failing conditions, logging build, minimal steps, hit criteria, observation window, hits vs. attempts, hypotheses, and counter-evidence. Record "not attempted" when untried. If not reproduced, list attempted conditions, differences from the original incident, missing clues, and next capture steps. For investigation-only requests, deliver confirmed facts and boundaries without entering implementation.
- **Distinguish reproduction from fix verification**: Once fix scope is agreed, retest the original scenario plus adjacent normal paths. Reuse the same `TEST` and `AC` IDs with distinct `EVID` IDs for before/after runs; treat prior runs as historical baselines only. For intermittent issues, match load and observation windows and add deterministic triggers, replays, or targeted regression tests that verify the fix mechanism. When the original scene cannot be recreated, state what substitute evidence covers. Non-reproduction alone cannot mark a fix `pass`: keep checks pending when evidence is insufficient, record execution blockers in the state machine, and rework if the defect still triggers.

## Evidence Rules

Keep the same `TEST` and `AC` IDs from the plan through the log and final report.
For a lightweight change without a plan, assign these IDs in the sketch.
Give each execution a new `EVID` ID within the work item.

- **Expected failures vs. verification regressions**: Planned TDD red runs and expected denials belong with the current evidence. They do not require a separate log. Pre-fix reproductions also do not count as verification failures. Preserve actual incident runs in `verify-log.md`. On unexpected regression or failed acceptance, capture context and append the failing run immediately, then fix and formally re-verify.
- **Single-pass vs. multi-round logging**: Record first-pass evidence and any `ISS-xxx` once, in `sketch.md` if eligible above, otherwise `verify.md`. For retries, incident reproductions and multi-round performance work, append runs to `verify-log.md` and reference applicable IDs in the conclusion.
- **Selective re-run & evidence reuse**: Reuse current EVID across stages, including Loop. Only run missing checks or those affected by implementation, dependencies, test conditions or acceptance criteria. Preserve earlier results and assign new EVID on reruns. Unrun checks remain pending without evidence IDs.

Every evidence record in `sketch.md`, `verify.md`, or `verify-log.md` must include:

- Stable ID: `EVID-xxx`
- Type: `unit|integration|contract|l3|e2e|screenshot|recording|static|format|build|manual|performance|security|migration`
- Command or manual procedure
- Actual exit code or pass/fail result (never fabricated)
- Timestamp
- Artifact path under `workitems/<feature_id>/evidence/` (when producing files/screenshots)
- Covered IDs: one or more `AC`, `TEST`, or `T`
- Freshness: run acceptance checks after the last relevant change in the feature worktree. Keep earlier runs for historical context only.
- Performance comparisons only: `protocol/PERFORMANCE.md` permits a traceable isolated baseline as a control. Remeasure it alongside the final build. Only the feature worktree may supply the final build and its acceptance evidence.

## Quantitative Gates

Default release gates:

- Requirement coverage: 100% of `FR/NFR` mapped to `AC`.
- Acceptance coverage: 100% of `AC` mapped to `TEST` and `EVID`.
- Task coverage: 100% of completed implementation tasks mapped to evidence.
- High priority defects: 0 unresolved.
- Conditional pass: allowed only with owner, expiry, risk, and rollback note.

## Platform Adaptation

Platform-specific files (`adapters/`, `.sdd/agent-routing.yaml`) may describe tool names and
agent mappings. They must not weaken protocol semantics. When platform instructions conflict
with this protocol, the stricter verification gate wins unless the user explicitly approves
an override and records it in `meta.yaml` and `release.md`.
