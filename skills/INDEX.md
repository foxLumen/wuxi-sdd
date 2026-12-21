# SDD Skills 索引

## 核心流程

### 标准流（多模块 / 有设计需要）

```text
[wuxi-sdd-wiki:query*] → wuxi-sdd-specify → wuxi-sdd-plan → wuxi-sdd-tasks → wuxi-sdd-implement → wuxi-sdd-review → wuxi-sdd-verify → [merge] → [wuxi-sdd-wiki:sync]
```

> `*` 表示**内置自动触发，也支持显式单独调用**：`wuxi-sdd-specify` / `wuxi-sdd-plan` 启动时自动做 `wuxi-sdd-wiki (query)`（若项目尚未初始化 `docs/wiki/` 则轻量冷启动 `init`），合回后自动衔接统一收口 `wuxi-sdd-wiki (sync)`（无新真相与无返工时快速核对跳过）。

| 阶段 | Skill | 角色 | 路由环节键 | 产物 |
|---|---|---|---|---|
| 写规格 | `wuxi-sdd-specify` | 资深需求分析师 | `analysis` | `spec.md`（+ 按需 `inputs/SOURCES.md` 与外部资料快照；前置内置 `wuxi-sdd-wiki:query`） |
| 出方案 | `wuxi-sdd-plan` | 技术架构师 | `analysis` + `research` | `plan.md`（+ 可选 `data-model.md` / `contracts/` / `research.md`） |
| 拆任务 | `wuxi-sdd-tasks` | 技术专家 | `analysis` | `tasks.md`（含并行分组 + 子智能体提示词） |
| 实现 | `wuxi-sdd-implement` | 软件工程师 | `coding` | 代码 + 单元测试（串行或并行模式） |
| 代码审查 | `wuxi-sdd-review` | 代码审查工程师 | `review`（强制新鲜只读） | `review.md` |
| 验证 | `wuxi-sdd-verify` | 测试工程师 | `browser`（L3 只读取证） | `verify.md` + `verify-log.md` + `evidence/`（合回后衔接 `wuxi-sdd-wiki:sync`） |

### 简易流（改动文件 ≤ 3 / 单点配置 / 原型）

```text
[wuxi-sdd-wiki:query*] → wuxi-sdd-sketch → wuxi-sdd-implement → [merge] → [wuxi-sdd-wiki:sync*]
```

> 简易流中 `docs/wiki/` 存在时自动只读 `query`（不强制初始化）；合回后仅当涉及对外行为、配置或环境变化时触发 `wuxi-sdd-wiki (sync)`。

### 端到端闭环（新需求 A1 / 问题修复 A2）

```text
wuxi-sdd-loop（Phase A 前置检索/原料固化与门禁 → Phase B 实现与审查 → Phase C 分层验收与三振修复 → Phase D 正式结论与 Wiki 统一收口）
```

---

## 知识与原料闭环层（贯穿首尾，内置自动触发 + 支持显式调用）

| Skill | 角色 | 何时使用 | 挂载位置 |
|---|---|---|---|
| `wuxi-sdd-wiki` | 知识库与文档治理专员 | 五大互不重叠模式：建库（`init`）、项目级外部/在线原料摄取（`ingest` → `docs/raw/`）、开工只读检索（`query`）、交付统一收口（`sync`：一次完成对账补录 + `docs/wiki/` 归并 + `lessons.md` 经验台账）、巡检（`lint`） | **内置自动**：`constitution` 联动 `init`；`sketch`/`specify`/`plan`/`loop` 前置 `query`（标准流+无库时自动轻量冷启动）；`loop` Phase D / `verify` 合回 / `release-review` 收尾 `sync`。<br>**显式调用**：老仓深度 `init`、喂入项目级资料 `ingest`、事后补录 `sync`、定期 `lint` |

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
| `wuxi-sdd-verify` | 测试工程师 | 需要正式证据化验证 | review 之后 |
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
| 个人项目 / 快速原型（≤ 3 文件） | 简易流：`wuxi-sdd-sketch`（自动 `query*`）→ `wuxi-sdd-implement` → 合回（按需 `wuxi-sdd-wiki:sync`） |
| 需求模糊，不知从哪下手 | `wuxi-sdd-sketch`（自动前置 `wuxi-sdd-wiki:query` + 固化 `inputs/`）→ 判断后进入对应流 |
| 需求清晰，有一定复杂度 | 标准流：`specify`（自动 `query` + `inputs/`）→ `plan` → `tasks` → `implement` → `review` → `verify` → 合回 + `wuxi-sdd-wiki:sync` |
| 导入项目级长期资料（第三方协议 / 行业规范 / 飞书总览） | `wuxi-sdd-wiki`（`ingest`）→ 固化至 `docs/raw/` 并提炼归并 `docs/wiki/` |
| 缺陷修复 / 端到端交付闭环 | `wuxi-sdd-loop`（A1 新需求 / A2 问题修复，内置前置检索/原料固化、三振止损、范围外隔离与 Phase D 统一收口） |
| 复杂 feature，多 User Story 可并行 | 标准流 + `tasks` 并行分组 + `implement` 轻量或子 worktree 并行 |
| 多 feature 同时开发 / 叠分支 | 标准流 + `wuxi-sdd-orchestrator`（`create` / `rebase --onto` / `merge`） |
| 需求中途变更 / 外部 PRD 改版 / 大工作区拆分 | `wuxi-sdd-change-control` → 更新 `inputs/` 快照并生成 `CR-xxx` 回写产物或拆出新 worktree |
| 交付收尾 / 事后补录 / 返工复盘 | `wuxi-sdd-wiki`（统一 `sync`：对账补录 + Wiki 归并 + 经验台账） |

---

## 核心协议与基线

位于同级共享技能 `wuxi-sdd-shared/`（消费仓库 `.sdd/` 若存在同名覆写或 `--standalone` 副本则优先），AI 必须读取本地文件，不得凭记忆推断：

| 文件 | 作用 |
|---|---|
| `wuxi-sdd-shared/SKILL.md` | 共享协议、模板、基线与脚本的统一资源索引与解析规则 |
| `wuxi-sdd-shared/protocol/SDD_PROTOCOL.md` | 追溯链路、三档规则、状态机与验证证据契约 |
| `wuxi-sdd-shared/protocol/WORKSPACE_ISOLATION.md` | worktree 隔离、并行边界、拆分、变基与合回协议 |
| `wuxi-sdd-shared/protocol/AGENT_ROUTING.md` | 三条核心原则（人机拍板口、审查与浏览器硬隔离、扁平 `agent`/`model` 路由） |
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

docs/wiki/                      # 项目活知识库与经验台账（wuxi-sdd-wiki）
  INDEX.md                      # 唯一入口索引
  lessons.md                    # 项目级返工/踩坑台账（observing → candidate → promoted）
  architecture.md / environment.md / glossary.md / domain/ / decisions/

.sdd/constitution.md            # 项目级工程宪章（wuxi-sdd-constitution）
.sdd/worktree.conf              # 工作区隔离配置
.sdd/agent-routing.yaml         # 扁平 agent / model 路由配置（可选）
.worktrees/{feature-slug}/      # 该 feature 的 git worktree（.gitignore）
workitems/.conflict-log.md      # 多 feature 冲突与共享资源排期（wuxi-sdd-orchestrator）
```
