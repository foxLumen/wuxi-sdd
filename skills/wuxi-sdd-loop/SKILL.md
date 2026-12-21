---
name: wuxi-sdd-loop
description: >-
  SDD 开发-验证-修复端到端闭环：支持新需求（A1）与问题修复（A2）双入口，内置前置项目知识库检索（无库轻量冷启动）与外部输入快照固化，
  范围无异议后按 tasks 实现 → 分层验证（L1/L2 → L3/接口，默认不盲写 E2E）→ 三振止损修复循环 →
  范围内通过后同步提交代码与 SDD 文档并自动执行 wuxi-sdd-wiki 统一收口。验收发现的范围外/历史问题只登记不顺手修、不阻塞本期交付。
  Use when 按 SDD 开发、需求交付闭环、问题修复闭环、bug 修复验证、验证-测试-修复、spec 无异议开始实现、补 E2E。
disable-model-invocation: true
license: MIT
metadata:
  version: "1.6.1"
  author: harry.ran
  role: 交付闭环编排者
---

# SDD Loop Skill（开发-验证-修复闭环）

> 在目标工作区根执行 `export SDD_RESOLVE=.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh`。全局或其他安装按同级 `../wuxi-sdd-shared/SKILL.md` 设置入口。下文 `protocol/`、`templates/`、`baselines/` 下的文件用 `"$SDD_RESOLVE" path <资源名>` 定位，当前工作区 `.sdd/` 覆写优先。

**定位**：新需求（A1）与问题修复（A2）两条入口共用同一套端到端交付闭环——先**生成或更新 SDD 产物**，在**范围无异议**后自动编排实现、分层验证与修复循环，并通过三振止损和范围外问题隔离守住变更边界。

| 入口 | 典型场景 | Phase A 侧重 |
|---|---|---|
| **A1 新需求** | 新 feature、能力扩展 | 建 worktree + 新建 workitem（按复杂度产 spec / plan / tasks） |
| **A2 问题修复** | bug、回归、联调/环境问题、验收失败项 | 挂靠已有 workitem 或新建修复 workitem，**登记问题 + 修复 AC** |

## 角色

**交付闭环编排者**：串联单点 SDD 技能，推动一个需求或缺陷从「范围对齐」走完「实现 → 验证 → 修复 → 交付」。各阶段细节委托对应 SDD 技能执行，不重复其全文。

| 阶段 | 委托 Skill | 产物 |
|---|---|---|
| 宪章对齐 | `wuxi-sdd-constitution` | `.sdd/constitution.md` 约束确认 |
| 工作区隔离 | `wuxi-sdd-orchestrator` / `"$SDD_RESOLVE" worktree` | 独立 worktree + feature 分支 |
| 草图 / 规格 | `wuxi-sdd-sketch` · `wuxi-sdd-specify` · `wuxi-sdd-clarify-analyze` | `sketch.md` / `spec.md` / `clarify.md` |
| 方案 / 任务 | `wuxi-sdd-plan` · `wuxi-sdd-tasks` | `plan.md` / `tasks.md` |
| 范围变更 | `wuxi-sdd-change-control` | 回写 spec / plan / tasks |
| 实现 | `wuxi-sdd-implement` | 代码 + 单元测试 + `tasks.md` 状态（按 `coding` 路由） |
| 独立审查 | `wuxi-sdd-review` | `review.md`（新鲜只读审查子对话，标准流推荐 / 扩展流必做） |
| 验证-修复闭环 | **本 skill Phase C** | `verify-log.md` / `verify-failures.md`（L3 委派浏览器子对话） |
| 正式结论 | `wuxi-sdd-verify` | `verify.md` 结论 |
| 知识检索与统一收口 | `wuxi-sdd-wiki` | Phase A 内置前置 `query`（无库时轻量冷启动 `init`）；Phase D 统一收口 `sync`（对账补录 + `docs/wiki/` 归并 + `lessons.md` 经验台账） |

## 输入

- 新需求描述 / 已有 workitem 目录，或缺陷报告（现象、复现步骤、日志/截图、来源单号）
- 项目工程宪章：`.sdd/constitution.md`（若存在）
- 项目环境与验收说明：消费仓库 `AGENTS.md` / `README.md` / `.sdd/` 或项目配套环境技能（按当前仓库读取，禁止跨项目套用命令）
- 若由外部问题单分诊技能（如各项目的 issue-triage）交接进入：读取其交接契约，入口固定为 **A2**，验收环境以该交接契约声明为准

**不启用**：纯问答、仅 code review、**既无 spec 也无问题登记**的随手改。

---

## 总流程

```text
Phase A  工作区就位 + 前置知识检索/原料固化 + 梳理登记（到范围门禁）
    ├─ A1 新需求 → 建 worktree + 内置 wuxi-sdd-wiki:query + 固化 inputs/ + 按复杂度产出 SDD 产物
    └─ A2 问题修复 → 确认 worktree + 内置 wuxi-sdd-wiki:query + 固化缺陷 inputs/ + 更新/新建 workitem（问题节 + 修复 AC）
    ↓ 规划门禁通过（phase 达 completed 且用户批准退出规划期）
Phase B  按 tasks 实现与独立审查（委托 wuxi-sdd-implement → wuxi-sdd-review）
    ↓ phase: review (completed) → phase: verify (pending)
Phase C  环境预检 → 分层验证 → 修复循环（三振止损置 blocked）→ 同步文档与提交
    ↓ AC / 修复标准达标
Phase D  wuxi-sdd-verify 正式结论 + 内置 wuxi-sdd-wiki (sync) 统一知识收口与合回（phase: closeout, status: completed）
```

---

## 工作流程

### Phase A：工作区就位与梳理登记

0. **工作区隔离（前置，遵循 `protocol/WORKSPACE_ISOLATION.md`）**：
   - **CLI / 非 Antigravity 场景**：执行 `"$SDD_RESOLVE" worktree create <slug> [--base <branch>] [--dir <路径>]`；
   - **Antigravity / 宿主托管场景**（凡含 Antigravity 参与的多 Agent 协同优先由 Antigravity 建区，供 Orca/Codex/Pi/DeepSeek 共享）：在宿主建好 worktree 后运行 `"$SDD_RESOLVE" worktree adopt <slug> [--name "<显示名>"] [--base <branch>]`；
   - 将输出的四元组 `base_branch` / `feature_branch` / `worktree_name` / `worktree` 写入 `meta.yaml`，在该 worktree 内落盘产物。
   - 已有 workitem 先执行 `"$SDD_RESOLVE" worktree check <slug>`；主检出纯文档/流程例外须已登记 `isolation_override`。
0.5. **内置知识检索与工作区输入固化（A1 / A2 共用，自动执行）**：
   - **前置知识检查**：若 `docs/wiki/INDEX.md` 已存在 → 自动按 `wuxi-sdd-wiki`（`query`）只读查阅 `INDEX.md`、`lessons.md`（匹配相关模块避坑条）及 0–3 篇关联页；若不存在且非简易单点改动 → 自动触发 `wuxi-sdd-wiki`（`init` 轻量冷启动）建最小 `docs/wiki/INDEX.md` + `lessons.md`，不阻塞主流程。
   - **原始输入固化**：若本次需求（飞书 PRD / Figma / 外部 PDF）或缺陷（工单 / 报错日志 / 截图）附带在线或外部资料，一次性固化至当前 worktree 的 `workitems/{YYYYMMDD}-{feature-slug}/inputs/`（`SOURCES.md` 登记 `SRC-xxx` + 静态快照/脱敏摘要；大二进制与敏感原件不入 git）。后续 Phase B–D 只读固化输入，中途外部文档改版走 `wuxi-sdd-change-control`。

#### A1 · 新需求

1. 读取 `.sdd/constitution.md`（如有），按复杂度选档：
   - **简易流**（改动文件 ≤ 3 / 单点配置 / 原型）：`wuxi-sdd-sketch`（产出 `sketch.md` 或简化 `spec.md`）
   - **标准流**（多模块 / 有设计需要）：`wuxi-sdd-specify` → `wuxi-sdd-plan` → `wuxi-sdd-tasks`
   - **扩展流**（跨服务 / 数据结构变更 / 高风险）：标准流 + `data-model.md` / `contracts/` + `wuxi-sdd-analyze`
2. 产物落盘至 `workitems/{YYYYMMDD}-{feature-slug}/`（若消费仓库已有前缀约定如 `FEAT-`，沿用该仓库既有目录命名）。
3. `spec.md` 含 Workitem-ID、FR/AC；凡存在 `[NEEDS CLARIFICATION]` / `[待确认]`，列出并**等待澄清**。

#### A2 · 问题发现 / 修复

**原则**：修复也须有可追溯 SDD 记录；禁止无登记直接改代码。

1. **定位归属**：
   - 属已有 feature → **更新**该 workitem（优先）
   - 跨 feature / 无归属 → 新建 `workitems/{YYYYMMDD}-fix-{issue-slug}/`（或沿用仓库既有命名）
2. **最少产物**（简化档通常足够）：

| 文件 | 必写内容 |
|---|---|
| `spec.md` 或问题节 | 来源、现象、复现步骤、期望 vs 实际、影响范围、**修复 AC（可验证）** |
| `tasks.md` | 至少 1 条修复任务 `T-xxx` + 验证任务（挂到已有 `tasks.md` 末尾亦可） |
| `verify-log.md` | 首轮记录：发现来源（单测/L3/日志/用户报告）、命令、失败证据 |
| `verify-failures.md` | 若来自验收失败或三振，更新对应 V-ID / 问题 ID |

3. **关联文档**（按问题类型按需更新）：
   - 环境 / 部署配置 → 项目环境文档或排障文档（`docs/` 对应目录）
   - API / 契约 → `contracts/`、接口文档、`plan.md` 接口节
   - 业务规则 / 架构变更 → 项目对应业务/架构文档与 `spec.md`/`plan.md`；范围扩大立即走 `wuxi-sdd-change-control`
4. **plan.md**：跨文件/跨模块修复补写 `plan.md`（根因、改动点、风险）；单点修复在 `tasks.md` 说明方案即可。

#### 门禁：范围无异议（满足全部才进入 Phase B）

- **A1**：`spec.md`（或简易流 `sketch.md`）存在且不违背宪章；标准流+已有 `plan.md`、`tasks.md`；无未解决的 `[NEEDS CLARIFICATION]`。
- **A2**：问题已登记可追溯；**修复 AC** 明确（含验证命令/场景）；关联 workitem 已创建或更新；无未解决的 `[待确认]`。
- **共用**：工作区检查通过；用户明确无异议（或指令等价于「按方案开始实现/修复」）。
- **未过门禁**：停在 Phase A，用 `wuxi-sdd-clarify-analyze` 或向用户提问，**禁止写实现代码**。

---

### Phase B：实现与独立审查（委托 `wuxi-sdd-implement` → `wuxi-sdd-review`）

1. 按 `wuxi-sdd-implement` 与 `protocol/AGENT_ROUTING.md` 执行 `tasks.md`（主对话调度、编码子对话在目标 worktree 内按 TDD 实现、不越出 `plan.md` 文件清单）。
2. 每完成一个 **logical chunk**：运行对应单测/静态检查 → 通过后由主对话更新 `tasks.md` 状态，并按下方 [Commit 策略](#commit-策略) 处理提交。
3. 全部实现任务完成后，**标准流推荐 / 扩展流强制**调用 `wuxi-sdd-review`（新鲜上下文、只读审查子对话）审查 `git diff` 与单测有效性；存在 P0 意见先由编码子对话修复至 `approve`。
4. 审查通过后（`phase: review, status: completed`），将 `meta.yaml` 切入 `phase: verify`、`status: pending`。

---

### Phase C：验证 → 测试 → 修复（闭环）

**目标**：使 `spec.md` AC、`verify.md` V-ID 或 A2 修复 AC 全部具备真实通过证据。

#### C.0 环境预检

- 按当前仓库的环境文档、`.sdd/` 配置或项目环境技能检查/启动本地或目标验收栈，并确认服务由**当前 worktree** 构建的产物提供（共享端口/容器先跑 `"$SDD_RESOLVE" worktree status` 排查占用）。
- 环境未就绪或冒烟失败时，**先修环境**再动业务代码。

#### C.1 分层验收顺序（强制）

```text
L1/L2 单测与静态检查  →  L3 浏览器/人工点验 + 接口验证  →  （默认结束；L4 E2E 仅可选）
```

| 层级 | 手段 | 默认策略 |
|---|---|---|
| **L1/L2** | 单元测试、组件测试、Lint / 格式化 / 类型检查 | ✅ 必跑回归 |
| **L3** | 浏览器交互点验（浏览器子智能体 / Playwright MCP / 人工）+ 接口断言 | ✅ **主验收**，逐条核对 AC / 修复 AC |
| **L4 E2E** | 新建或扩展持久化 E2E 脚本（如 `smoke*.spec.ts`） | ❌ **默认不自动新建** |

**何时才写 L4 E2E**（满足其一）：① 用户明确要求；② `tasks.md` 中已有排期任务且 L3 已验通；③ `spec.md` 在 Phase A 明确声明须交付 E2E。禁止用新写 E2E 代替首次 L3 点验；遇到不稳定（flaky）UI 优先人工 L3 + API 断言。

无法自动化的项记录到 `verify-failures.md` + 人工 L3 证据（写入 `verify-log.md`），不阻塞其余已覆盖 AC。

#### C.2 修复循环与三振止损

```text
验证 → 失败定位 → 最小 diff 修复 → 再验证（同一 AC / V-ID / 问题 ID）
```

| 规则 | 要求 |
|---|---|
| **三振止损** | 同一 AC / V-ID / 问题 **连续 ≥ 3 轮**修复仍失败 → 写入 `verify-failures.md`（含已尝试方案与根因假设）并将 `meta.yaml` 置为 `status: blocked` → **停止自动修复** → 上报主对话/用户重新定因或改策略 |
| **环境优先** | 报错先核对服务健康状态、日志与构建产物是否来自本 worktree |
| **最小 diff** | 只修当前失败项，不顺手重构无关代码 |
| **每轮记录** | 在 `verify-log.md` 沿用计划或草图的 TEST 和 AC，每次执行分配新 EVID，记录时间、命令、退出码、实测结果、附件及失败原因。重试时保留原记录。 |
| **范围外只登记** | 与本期 spec/tasks 无关的失败项转入下方隔离规则，**不在本轮 diff 中顺手修** |

#### 历史 / 范围外问题隔离登记

验收时常暴露历史缺陷（无关模块格式化违规、其他 feature 失败、既有环境差异）。满足以下任一即视为范围外：
- 不在当前 `spec.md` FR/AC 或 `tasks.md` 修复范围内；
- 失败位于本次改动未触及的模块/文件；
- 用户或父 workitem 已声明「后续处理 / 只记录不改」。

**处理纪律（强制）**：
1. 登记到当前 workitem 的 `verify-log.md`「范围外 / 历史问题」小节，并追加 `- [ ] ISS-xxx ...` 到 `tasks.md` 末尾「待处理」区块（若属既有 V-ID 同步更新 `verify-failures.md`）。
2. **禁止**为了跑绿全量校验而在本期顺手修范围外问题；**禁止**混入本期 commit。
3. 只要**本期范围内 AC** 全部通过且范围外问题已登记，即视为本轮验收通过，**不被范围外失败阻塞**。

```markdown
## 范围外 / 历史问题（本次不修改）

| ID | 发现命令 | 现象 | 建议归属 | 状态 |
|---|---|---|---|---|
| ISS-001 | `<实际命令>` | `<现象摘要>` | `<建议归属 workitem/模块>` | open |
```

#### C.3 代码-文档一致性自检（每轮通过后、提交前）

逐条对照已完成 `T-xxx` 的改动，按需同步受影响文档（未触发则跳过）：

| 变更类型 | 必须同步的文档 |
|---|---|
| 接口签名 / 路径 / 响应结构变更 | `contracts/`、API 文档、`plan.md` 接口节 |
| 业务规则 / 流程变更 | `spec.md` AC、项目业务文档（若有） |
| 架构 / 依赖 / 文件清单变更 | `plan.md` File Map（重大变更走 `wuxi-sdd-change-control`） |
| 环境 / 启动 / 部署步骤变更 | 项目环境说明 / README / 排障文档 |

存在不一致但不属本期范围 → 记入 `verify-log.md` 与 `tasks.md` 待处理，不阻塞本期。

#### C.4 退出条件

- **A1**：核心 AC 全部通过（或已记录带条件的缺口），不强求已写 E2E；
- **A2**：修复 AC 全部通过且回归未引入新问题；
- 或三振项已写入 `verify-failures.md` 且用户接受降级/暂停；
- 范围外问题已登记在 `verify-log.md`；
- 范围内已通过的改动与同轮 SDD 产物已按 [Commit 策略](#commit-策略) 处理。

---

### Phase D：正式验证与收尾

1. 委托 `wuxi-sdd-verify` 更新 `verify.md`，按 TEST 和 AC 引用每项测试最近一次有效的 EVID。已有执行记录直接引用，实际重跑才分配新编号。A2 可做增量验证并更新对应 AC/V-ID。
2. 按下方提交策略处理 `verify.md`、`verify-log.md` 和 `meta.yaml` 的改动。
3. **内置统一知识收口（`wuxi-sdd-wiki` `sync` 模式，一次完成对账、归并与经验沉淀）**：
   - 自动调用 `wuxi-sdd-wiki`（`sync`），按产出物去向一次过三步（无对应内容即标「无增量」跳过）：
     - ① 核对代码-文档一致性与越界检查；
     - ② 若改变了项目架构、领域规则、接口契约或环境配置，将已确认新真相覆盖归并到 `docs/wiki/`（若 `inputs/` 中有跨需求长期复用原料，按需归档到 `docs/raw/`）；
     - ③ 若本次出现三振返工（`verify-failures.md`）、Review P0 或典型踩坑，去重累加记入项目级 `docs/wiki/lessons.md`（达到晋升阈值或高危再标 `candidate` 交人工评估是否入模块 Wiki 或 `.sdd/constitution.md`）；
   - A2 涉及跨环境或典型排障根因时，可将背景/根因/处置命令沉淀到项目排障/事故文档（可选择已安装的复盘技能协助整理）。
4. **合回与上线观察**：验证通过后可用 `"$SDD_RESOLVE" worktree merge <slug>` 合回 `base_branch`（外部托管 worktree 默认保留宿主目录，必要时加 `--remove-external`；远程 PR 合入用 `remove <slug> --delete-branch --merged`）；不启用上线观察的交付随 `wuxi-sdd-wiki (sync)` 在 `base_branch` 收口置 `phase: closeout, status: completed` 并记录 `merged_into`；涉及正式环境发布的改动，继续走 `wuxi-sdd-release-review` 完成发布审批与观察窗闭环。

---

## Commit 策略

### 触发原则（自动 vs 确认）

- **用户显式启用闭环自动提交**（如直接调用 `/wuxi-sdd-loop`、指令明确要求「验证通过后自动提交」、或消费仓 `.sdd/constitution.md` / 上游交接契约明确授权自动 commit）：**范围内验证通过后立即 commit**，无需逐次询问。
- **未获自动提交授权时**：严格遵守仓库「用户未指示不自动 commit」原则——整理好待提交文件清单与建议 commit message，回报验收证据待用户确认后提交。

### 合并与粒度原则

- **同轮合提（默认）**：同一 logical chunk / 同一轮修复产生的**代码改动**与对应 **SDD 产物**（`tasks.md`、`verify-log.md`、`verify-failures.md` 及 C.3 触发的文档同步）**合并进同一个 commit**，禁止事后单独补 `docs(sdd):` 导致代码与文档历史脱节。
- **允许单独 `docs(sdd):` commit 的情形**：仅限 Phase A 门禁前尚无代码改动时，以及 Phase D 收尾写入 `verify.md` 结论且当轮无代码变更时。
- **遵循 Conventional Commits**（如 `feat(<scope>):`、`fix(<scope>):`、`test(e2e):`、`docs(sdd):`），所有提交必须落在 feature worktree 的 feature 分支上。
- **禁止提交**：范围内验证仍失败、三振停损中、密钥/本地 `.env`、测试临时产物（如 `test-results/`、`playwright-report/`）。

---

## 质量门禁

- 未过工作区检查（`"$SDD_RESOLVE" worktree check`）且无 `isolation_override` → 停止。
- Phase A 范围门禁未过（无 spec/问题登记、存在未决 `[NEEDS CLARIFICATION]`）→ 禁止写实现代码。
- 同一问题三振（≥ 3 轮未解决）→ 强制停损并记录 `verify-failures.md`，禁止无限重试。
- 严禁伪造验证结果或退出码；严禁将范围外修复夹带进本期 commit。

## 输出文件

全部位于当前 worktree 的 `workitems/{YYYYMMDD}-{feature-slug}/`（路径相对仓库根）：

- `meta.yaml`、`inputs/SOURCES.md`（有外部/在线输入时）、`spec.md`（或 `sketch.md`）、`plan.md`（按档位）、`tasks.md`
- `verify-log.md`（每轮验证命令、通过/失败、范围外问题小节）
- `verify-failures.md`（三振或无法自动化的失败追踪，按需）
- `verify.md`（Phase D 由 `wuxi-sdd-verify` 产出）

## 通用约束

- 不要跳过范围门禁直接写代码，除非用户明确要求。
- 对不确定信息使用 `[NEEDS CLARIFICATION: ...]` 标记，不要假设。
- 所有路径相对当前消费仓库根目录（`.sdd/...`、`workitems/...`、`.worktrees/...`），禁止本机绝对路径与跨项目命令硬编码。
- 变更、验证证据与范围外登记必须可追溯。
- 产物服务于可重复验证与干净提交，避免空泛描述。
