# SDD Skills 索引

## 核心流程

### 标准流（需定义业务规则、比较方案或协调模块依赖）

```text
[wuxi-sdd-wiki:query*] → wuxi-sdd-specify → wuxi-sdd-plan → wuxi-sdd-tasks → wuxi-sdd-implement → [wuxi-sdd-review] → wuxi-sdd-verify → [merge] → [wuxi-sdd-wiki:sync*]
```

> 规划路径看设计取舍（不按文件数或工期），审查与验证按 `SDD_PROTOCOL.md` 的 `lane × risk_level` 矩阵与 `policies.review_policy`（默认 `risk`，兼容 `require_independent_review: true`）决定。扩展流与高风险改动强制独立审查并正式验证；纯错别字/注释等 L0 微改可免建工作项。

| 阶段 | Skill | 角色 | 路由环节键 | 产物 |
|---|---|---|---|---|
| 写规格 | `wuxi-sdd-specify` | 资深需求分析师 | `analysis` | `spec.md`（+ 按需 `inputs/SOURCES.md` 与外部资料快照；前置内置 `wuxi-sdd-wiki:query`） |
| 出方案 | `wuxi-sdd-plan` | 技术架构师 | `analysis` + `research` | `plan.md`（+ 可选 `data-model.md` / `contracts/` / `research.md`） |
| 拆任务 | `wuxi-sdd-tasks` | 技术专家 | `analysis` | `tasks.md`（含并行分组 + 子智能体提示词） |
| 实现 | `wuxi-sdd-implement` | 软件工程师 | `coding` | 代码 + 单元测试（串行或并行模式） |
| 代码审查 | `wuxi-sdd-review` | 代码审查工程师 | `review`（强制新鲜只读） | `review.md` |
| 验证 | `wuxi-sdd-verify` | 测试工程师 | `browser`（L3 只读取证） | `verify.md`，按需记录 `verify-log.md` 和 `evidence/` |

### 简易流（目标明确、可沿用已有做法、无新设计取舍；不限文件数）

```text
[wuxi-sdd-wiki:query*] → wuxi-sdd-sketch → wuxi-sdd-implement → [wuxi-sdd-review] → [wuxi-sdd-verify] → [merge] → [wuxi-sdd-wiki:sync*]
```

> 低风险简易流首次通过且无必审或正式验收要求时，用 `sketch.md` 记录 `AC → TEST → EVID`，随代码同提 `meta.yaml`。中风险走正式验证，高风险另需独立审查。性能优化按 `protocol/PERFORMANCE.md` 留证。所有入口合回前先核对 `SDD_PROTOCOL.md`「合并前提」。

### 端到端闭环（新需求 A1 / 问题修复 A2）

```text
wuxi-sdd-loop（Phase A 前置检索/原料固化与门禁 → Phase B 实现与按需审查 → Phase C 复用证据、按需补验 → Phase D 核对合并前提、按需同步 Wiki）
```

---

## 知识与原料闭环层（贯穿首尾，内置自动触发 + 支持显式调用）

| Skill | 角色 | 何时使用 | 挂载位置 |
|---|---|---|---|
| `wuxi-sdd-wiki` | 知识库与文档治理专员 | 五大互不重叠模式：建库（`init`）、项目级外部/在线原料摄取（`ingest` → `docs/raw/`）、开工只读检索（`query`）、交付统一收口（`sync`：一次完成对账补录 + `docs/wiki/` 归并 + `lessons.md` 经验台账）、巡检（`lint`） | **内置自动**：`constitution` 联动 `init`；`sketch`/`specify`/`plan`/`loop` 前置 `query`（仅标准流和扩展流缺库时轻量初始化）；`loop` Phase D / `verify` 合回 / `release-review` 收尾按需 `sync`。<br>**显式调用**：老仓深度 `init`、喂入项目级资料 `ingest`、事后补录 `sync`、定期 `lint` |

---

## 可选治理层（按需叠加）

### 规格质量与工程基线

| Skill | 角色 | 何时使用 | 插入位置 |
|---|---|---|---|
| `wuxi-sdd-sketch` | 产品经理 | 需求模糊时梳理骨架、固化单次输入与三档路径判断 | 任意新需求最前端 |
| `wuxi-sdd-clarify-analyze` | 需求分析师 | spec 有模糊点需消除 | specify 之后，plan 之前 |
| `wuxi-sdd-analyze` | 质量保证工程师 | 实现前三方联检（spec+plan+tasks） | tasks 之后，implement 之前 |
| `wuxi-sdd-constitution` | 技术 Lead | 项目级工程原则与技术基线配置（初始化一次，联动建立 `docs/wiki/` 最小骨架） | 项目初始化 / 需求对齐时 |

### 验证、审查与发布

| Skill | 角色 | 何时使用 | 插入位置 |
|---|---|---|---|
| `wuxi-sdd-review` | 代码审查工程师 | 新鲜只读上下文审查 `git diff` 与单测有效性 | implement 之后，verify 之前 |
| `wuxi-sdd-verify` | 测试工程师 | 需要正式证据化验证 | 实现及必要的 review 之后 |
| `wuxi-sdd-loop` | 交付闭环编排者 | 新需求或 bug 需端到端实现-验证-修复三振闭环 | 贯穿 Phase A–D |
| `wuxi-sdd-release-review` | 发布经理 | 发布前全链路审查 + 部署后冒烟与观察窗核查（`stable` / `monitoring` / `rollback`） | verify 之后及部署上线后 |

### 并行协作与变更

| Skill | 角色 | 何时使用 | 插入位置 |
|---|---|---|---|
| `wuxi-sdd-orchestrator` | 项目经理 | 分配独立 worktree + 分支，多 feature 冲突检测、叠分支变基与共享资源排期 | 任何 feature 落盘第一份产物前 |
| `wuxi-sdd-change-control` | 变更经理 | 需求中途变更或大工作区中途拆分 | 任意阶段，变更/拆分时触发 |

---

## 场景推荐

| 场景 | 推荐流程 |
|---|---|
| 个人项目 / 明确可复用做法的小需求（不限文件数） | 简易流：`wuxi-sdd-sketch`（自动 `query*`）→ `wuxi-sdd-implement` → [按风险 `review`/`verify`] → 合回（按需 `wuxi-sdd-wiki:sync`） |
| 需求模糊，不知从哪下手 | `wuxi-sdd-sketch`（自动前置 `wuxi-sdd-wiki:query` + 固化 `inputs/`）→ 判断后进入对应流 |
| 需求清晰，有一定复杂度 | 标准流：`specify`（自动 `query` + `inputs/`）→ `plan` → `tasks` → `implement` → [按策略 `review`] → `verify` → 合回后按需 `wuxi-sdd-wiki:sync` |
| 导入项目级长期资料（第三方协议 / 行业规范 / 飞书总览） | `wuxi-sdd-wiki`（`ingest`）→ 固化至 `docs/raw/` 并提炼归并 `docs/wiki/` |
| 缺陷修复 / 端到端交付闭环 | `wuxi-sdd-loop`（A1 新需求 / A2 问题修复，内置前置检索/原料固化、三振止损、范围外隔离与 Phase D 统一收口） |
| 复杂 feature，多 User Story 可并行 | 标准流 + `tasks` 并行分组 + `implement` 轻量或子 worktree 并行 |
| 多 feature 同时开发 / 叠分支 | 标准流 + `wuxi-sdd-orchestrator`（`create` / `rebase --onto` / `merge`） |
| 需求中途变更 / 外部 PRD 改版 / 大工作区拆分 | `wuxi-sdd-change-control` → 更新 `inputs/` 快照并生成 `CR-xxx` 回写产物或拆出新 worktree |
| 交付收尾 / 事后补录 / 返工复盘 | `wuxi-sdd-wiki`（统一 `sync`：对账补录 + Wiki 归并 + 经验台账） |

---

## 核心协议与基线

位于同级共享技能 `wuxi-sdd-shared/`（消费仓库 `.sdd/` 若存在同名覆写或 `--standalone` 副本则优先），按当前阶段读取本地文件对应章节，复用本轮已核实的内容。

| 文件 | 作用 |
|---|---|
| `wuxi-sdd-shared/SKILL.md` | 共享协议、模板、基线与脚本的统一资源索引与解析规则 |
| `wuxi-sdd-shared/protocol/SDD_PROTOCOL.md` | 追溯链路、三档规则、状态机与验证证据契约 |
| `wuxi-sdd-shared/protocol/WORKSPACE_ISOLATION.md` | worktree 隔离、并行边界、拆分、变基与合回协议 |
| `wuxi-sdd-shared/protocol/AGENT_ROUTING.md` | 三条核心原则（人机拍板口、审查与浏览器硬隔离、扁平 `agent`/`model` 路由） |
| `wuxi-sdd-shared/protocol/PERFORMANCE.md` | 性能优化与性能回退修复的基线、实验分组、复盘留存与复算协议 |
| `wuxi-sdd-shared/baselines/karpathy-workflow.md` | 工程工作流基线（所有项目默认启用） |
| `wuxi-sdd-shared/baselines/spring-code-style.md` / `spring-javaformat.md` | Java/Spring 基线（按 `.sdd/constitution.md` 显式启用） |
| `wuxi-sdd-shared/scripts/sdd-resolve.sh` | 入口设置见共享技能说明。在目标工作区用 `"$SDD_RESOLVE" path <资源名>` 解析文件，`"$SDD_RESOLVE" worktree status` 查看工作区 |
| `wuxi-sdd-shared/scripts/sdd-worktree.sh` | 工作区隔离脚本（自动定位消费仓库主检出并读取 `.sdd/worktree.conf`） |

---

## 产物目录

```text
workitems/{YYYYMMDD}-{feature-slug}/       # 变更流水（在其 worktree 内创建、随 feature 分支提交）
  meta.yaml                     # lane、正交 phase×status、并行依赖、四元组（base_branch / feature_branch / worktree_name / worktree）
  inputs/                       # 本次需求/修复原始输入快照（Phase A 入口一次性固化）
    SOURCES.md                  # 来源索引表（SRC-xxx、原链接/文件、拉取日期、版本、脱敏状态）
    *.md / assets/              # 在线文档静态快照、PDF/Office 提取摘要、关键原型/报错截图
  sketch.md                     # 需求草图（wuxi-sdd-sketch，简易流）
  spec.md                       # 规格（wuxi-sdd-specify）
  clarify.md                    # 歧义澄清（wuxi-sdd-clarify-analyze，可选）
  plan.md                       # 技术方案（wuxi-sdd-plan）
  data-model.md / contracts/ / research.md
  tasks.md                      # 任务清单（wuxi-sdd-tasks）
  subagent-prompts/phase-N.md   # 子智能体提示词（并行模式）
  analysis.md                   # 实现前一致联检（wuxi-sdd-analyze，可选）
  review.md                     # 独立代码与单测审查（wuxi-sdd-review）
  verify-log.md / verify-failures.md  # wuxi-sdd-loop 验收日志与三振失败追踪
  verify.md / evidence/         # 正式验证报告与证据附件（wuxi-sdd-verify）
  release.md                    # 发布审查（wuxi-sdd-release-review，可选）

docs/raw/                       # 项目级跨需求长期只读原料池（wuxi-sdd-wiki ingest）
  INDEX.md                      # 项目原料清单（SRC-xxx、来源、拉取时间、版本、快照路径）
  *.md / assets/                # 第三方协议、行业规范、旧系统说明等只读快照/提取稿（大文件/敏感件不入 git）

docs/wiki/                      # 项目结构化活知识库与经验台账（wuxi-sdd-wiki，与 docs/raw/ 物理隔离）
  INDEX.md                      # 分区导航入口（全局总览 / 业务体系 / 技术体系 / 决策与经验，无日期列）
  overview.md                   # L1 全局视角：项目定位、核心业务主链路与业务↔技术唯一主映射表
  lessons.md                    # 项目级返工/踩坑台账（observing → candidate → promoted）
  business/                     # 按需：glossary.md + <domain>.md（业务规则、状态流转与异常口径）
  tech/                         # 按需：architecture.md、operations.md + <module>.md（拓扑、横切不变式与源码指针，反抄写）
  decisions/                    # 按需：关键业务与技术取舍 ADR

.sdd/constitution.md            # 项目级工程宪章（wuxi-sdd-constitution）
.sdd/worktree.conf              # 工作区隔离配置
.sdd/agent-routing.yaml         # 扁平 agent / model 路由配置（可选）
.worktrees/{feature-slug}/      # 该 feature 的 git worktree（.gitignore）
workitems/.conflict-log.md      # 多 feature 冲突与共享资源排期（wuxi-sdd-orchestrator）
```
