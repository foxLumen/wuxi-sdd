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

## Complexity Tiers（三档规则）

| Tier / Lane | Typical Trigger | Required Minimum Artifacts |
|---|---|---|
| **简易流（`sketch-implement`）** | 改动文件 ≤ 3 / 单点配置 / 原型 / 无跨服务或库表变更 | `meta.yaml` + `sketch.md`（或简化 `spec.md`） |
| **标准流（`standard`）** | 多模块 / 有架构设计需要 / 1–3 天 | `meta.yaml` + `spec.md` + `plan.md` + `tasks.md` |
| **扩展流（`extended`）** | 跨服务 / 跨端 / 数据结构变更 / 高风险 / >3 天 | 标准流 + `data-model.md` / `contracts/` + `wuxi-sdd-analyze` + `wuxi-sdd-review` + `wuxi-sdd-verify` |

## Standard IDs

| Prefix | Meaning | Required Location |
|---|---|---|
| `FR-xxx` | Functional requirement | `spec.md` |
| `NFR-xxx` | Non-functional requirement | `spec.md` |
| `AC-xxx` | Acceptance criterion | `spec.md` or `sketch.md` |
| `PLAN-xxx` | Technical plan item | `plan.md` |
| `T-xxx` | Implementation or verification task | `tasks.md` |
| `TEST-xxx` | Test case or check | `plan.md` or `sketch.md`, `verify-log.md`, `verify.md` |
| `EVID-xxx` | Evidence record | `verify.md`, `verify-log.md` |
| `ISS-xxx` | Out-of-scope or historical issue (record only) | `verify-log.md`, `tasks.md` |
| `RISK-xxx` | Risk or release concern | `clarify.md`, `release.md` |
| `CR-xxx` | Change request | `meta.yaml`, changed artifacts |
| `SRC-xxx` | External/raw input source record | `inputs/SOURCES.md`, `docs/raw/INDEX.md` |

Work item identity:

- Directory: `workitems/{YYYYMMDD}-{feature-slug}/` (creation date + stable slug; consumer repos with an existing prefix such as `FEAT-` may preserve it).
- `Workitem-ID`: `{YYYYMMDD}-{HHmmss}-{SSS}-{uuuuuu}` (creation instant to the microsecond, globally unique), written to both `spec.md` and `meta.yaml`.
- Branch / worktree: `base_branch`, `feature_branch`, `worktree_name`, `worktree` (repo-relative or vendor-neutral `@sibling/...` / `@home/...` / `@external/...`) in `meta.yaml` (see `WORKSPACE_ISOLATION.md`).

## State Machine（正交双层状态机：`phase × status`）

`meta.yaml` uses two **orthogonal** snake_case dimensions:

1. **`phase`（宏观交付阶段 — Where，12 个纯阶段名，按三档流裁剪）**：
   ```text
   sketch -> specify -> clarify -> plan -> tasks -> analyze -> implement -> review -> verify -> release -> observe -> closeout
   ```
   - `sketch-implement`: `sketch -> implement -> [verify] -> closeout`
   - `standard`: `specify -> [clarify] -> plan -> tasks -> implement -> review -> verify -> [release -> observe] -> closeout`
   - `extended`: `specify -> [clarify] -> plan -> tasks -> analyze -> implement -> review -> verify -> [release -> observe] -> closeout`
   - Final stage `closeout` covers merging back to `base_branch`, recording `merged_into`, and running `wuxi-sdd-wiki` (`sync`); reaching `phase: closeout` + `status: completed` closes the work item (legacy `phase: done` is read-compatible).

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
- **Entering `phase: implement`（规划态退出硬门禁）**: MUST satisfy all three: (1) `"$SDD_RESOLVE" worktree check <slug>` exits 0; (2) all prior planning phases for the active `lane` reached `completed` (including `analyze` for `extended` and frozen snapshots for required raw inputs); (3) user explicitly approved leaving planning (not in read-only Plan Mode).
- `implement`: all scoped tasks and unit tests pass inside the feature worktree.
- `review`（`extended` 必做 / `standard` 推荐）: fresh-context read-only `wuxi-sdd-review` outputs `approve` (0 P0 issues) in `review.md`; `request_changes` rolls back to `phase: implement, status: rework`.
- `verify`: each `AC` has real passing evidence inside the same worktree (`pass` or signed-off `conditional_pass`); `verify.md` and `meta.yaml` committed together. `fail` rolls back to `phase: implement, status: rework`.
- `release`（按需启用 `wuxi-sdd-release-review` 阶段一）: `release.md` pre-release gate outputs `approve` / signed-off `conditional_approve` with rollback & observability ready; commit before merging back to `base_branch`.
- `observe`（按需启用 `wuxi-sdd-release-review` 阶段二）: deployment recorded in `release.md`, smoke checks & observation window metrics match `plan.md` Observability (`stable` → `observe: completed`; `monitoring` → `observe: in_progress`; `rollback` → record recovery evidence + `lessons.md` high-severity `candidate`, set `observe: rework` and re-enter `implement: rework`).
- `closeout`: merged into `base_branch` (recording `merged_into` in closeout commit on `base_branch`, never back-writing to a merged feature branch), worktree archived/cleaned, and `wuxi-sdd-wiki` (`sync`) consolidated into `docs/wiki/` & `docs/wiki/lessons.md`. Projects without online deployment transition directly from `verify (completed)` to `closeout`.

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
- **Living Wiki & Unified Sync (`wuxi-sdd-wiki`, Built-In Cross-Cutting Loop)**: `wuxi-sdd-wiki` is a default cross-cutting lifecycle loop (built-in auto-hooks + explicit standalone invocation), not merely optional governance:
  - **Entry auto-hook**: `wuxi-sdd-sketch` / `wuxi-sdd-specify` / `wuxi-sdd-plan` / `wuxi-sdd-loop` Phase A automatically run `wuxi-sdd-wiki` (`query`) against `docs/wiki/INDEX.md` and `docs/wiki/lessons.md` (and lightweight `init` bootstrap when missing on standard/extended/`wuxi-sdd-loop` tiers).
  - **Closeout auto-hook**: After merge / `wuxi-sdd-loop` Phase D / `wuxi-sdd-release-review` (`stable` or `rollback`), automatically run unified `wuxi-sdd-wiki` (`sync`), which in one pass covers (1) diff-to-doc consistency & retrofit check, (2) long-lived truth consolidation into `docs/wiki/` (and optional promotion of reusable `inputs/` to `docs/raw/`), and (3) rework/incident lesson logging in `docs/wiki/lessons.md` with frequency/severity promotion gates into `.sdd/constitution.md` or module wiki pages.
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
| Enabled stack baselines (per `.sdd/constitution.md`) | Corresponding style, format, lint, and static analysis checks |

Agents may add evidence but must not remove required evidence without recording an
approved risk in `release.md` or `verify.md`.

## Evidence Rules

Keep the same `TEST` and `AC` IDs from the plan through the log and final report.
For a lightweight change without a plan, assign these IDs in the sketch.
Give each execution a new `EVID` ID within the work item. Append retries to
`verify-log.md` without replacing failed runs. In `verify.md`, reference the
latest applicable run for each test. Leave unrun checks pending with no evidence ID.

Every evidence record in `verify.md` or `verify-log.md` must include:

- Stable ID: `EVID-xxx`
- Type: `unit|integration|contract|l3|e2e|screenshot|recording|static|format|build|manual|performance|security|migration`
- Command or manual procedure
- Actual exit code or pass/fail result (never fabricated)
- Timestamp
- Artifact path under `workitems/<feature_id>/evidence/` (when producing files/screenshots)
- Covered IDs: one or more `AC`, `TEST`, or `T`
- Freshness: evidence must be generated after the last relevant code change inside the feature worktree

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
