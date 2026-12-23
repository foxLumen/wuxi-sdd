---
name: wuxi-sdd-wiki
description: >-
  单项目结构化活知识库、只读原料摄取与交付统一收口（Structured Living Wiki + Isolated Raw Inputs + Unified Sync）：
  贯穿 SDD 首尾（内置自动挂载，亦可显式单独调用）；以 docs/wiki/overview.md 建立「业务域 ↔ 技术落点」全局映射，
  按 business/ 与 tech/ 双主线稳定两层组织当前真相（技术侧遵循反抄写铁律），与 docs/raw/ 物理隔离防止检索污染；
  提供 init / ingest / query / sync / lint 五大模式，可选衔接跨项目全局 Wiki（$SDD_GLOBAL_WIKI_DIR）。
  Use when 初始化项目 wiki、建立业务与技术全局视图、导入外部长期参考资料、查项目架构/领域文档、实现与文档一致性检查、更新过期文档、补写 SDD 文档、同步知识库、迭代复盘与经验沉淀、巡检 wiki 断链与待晋升条目。
license: MIT
metadata:
  version: "3.0.2"
  author: harry.ran
  role: 知识库与文档治理专员
---

# SDD Wiki Skill（结构化活知识库 · 原料摄取 · 统一收口）

> 在目标工作区根执行 `export SDD_RESOLVE=.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh`。全局或其他安装按同级 `../wuxi-sdd-shared/SKILL.md` 设置入口。下文 `protocol/`、`templates/`、`baselines/` 下的文件用 `"$SDD_RESOLVE" path <资源名>` 定位，当前工作区 `.sdd/` 覆写优先。

贯穿 SDD 生命周期首尾的单项目知识与文档治理中枢：**默认内置挂载在核心流程首尾自动触发，同时支持随时显式单独调用**。用清晰的「全局鸟瞰 + 业务体系 + 技术体系 + 治理台账」结构维护项目当前真相，并与只读外部原料物理隔离。

## 五层资产分工

| 层次 | 目录 / 文件 | 性质 | 维护原则 |
|---|---|---|---|
| **原始输入（Raw Inputs）** | 项目级（按需）：`docs/raw/`（含 `INDEX.md`）<br>工作区级：`workitems/{YYYYMMDD}-{slug}/inputs/`（含 `SOURCES.md`） | 不可篡改的外部/在线原始材料快照与来源清单 | **与 `docs/wiki/` 物理隔离**（防全文检索误把旧原文当现状）；无外部长期协议的项目无需建 `docs/raw/`；单次需求资料留在工作项 `inputs/`，改版走 `wuxi-sdd-change-control` |
| **变更流水（Delta）** | `workitems/{YYYYMMDD}-{slug}/` | 按需求切片的不可变历史记录 | 随 feature 分支演进与归档；缺失时按门槛回溯补录 |
| **现状真相（Living Wiki）** | `docs/wiki/`（`INDEX.md`、`overview.md`、按需 `business/`、`tech/`、`decisions/`） | 按**全局总览 + 业务 + 技术**组织的最新现状快照 | 业务写清规则与原因，**技术严守反抄写铁律**（写边界、横切机制与源码指针，不手抄代码/表字段/API 明细）；增量覆盖更新，不堆流水 |
| **经验台账（Lessons）** | `docs/wiki/lessons.md` | 项目级返工/踩坑观察池 | 跨 workitem 累加计数；仅达阈值或高危且经人评估后才晋升 |
| **工程红线（Constitution）** | `.sdd/constitution.md` | 简短、高频、每次必读的全局硬约束 | 只接纳经评估晋升的通用红线，防止偶发踩坑污染全局 |

## 双通道触发机制

- **内置自动触发**：
  - **项目启动**：`wuxi-sdd-constitution` 初始化时联动 `init` 建立最小骨架；
  - **开工前置**：同一范围只查询一次已有 Wiki；未建库时仅标准流和扩展流自动轻量冷启动 `init`，从 Loop 进入的简易流跳过初始化；
  - **交付收尾**：Loop 与 Verify 合回后有长期规则、全局映射、技术机制、配置、环境、经验或性能复盘需沉淀时在最新基线统一 `sync` 一次（重复执行必须幂等）；发布观察按 `stable` / `rollback` 要求处理。
- **显式独立调用**：老项目建立全局视角 `init`、导入长期外部协议 `ingest`、纯查询 `query`、事后补录或专项复盘 `sync`、定期巡检 `lint`。

## 角色与会话分工

**知识库与文档治理专员**（按 `.sdd/agent-routing.yaml` 的 `docs` / `wuxi-sdd-wiki` 路由执行，见 `protocol/AGENT_ROUTING.md`）：只忠实反映已验证事实与代码现状，不重新设计需求，对编造背景、篡改原文、掩盖越界改动零容忍；涉及宪章晋升或疑似偏离规格的拍板交主对话请用户确认。

## 输入

- 操作模式：`init` | `ingest` | `query` | `sync` | `lint`（未指定时按意图自动判断）
- 外部/在线资料（`ingest` 时）：第三方协议、行业规范、遗留系统说明等跨需求长期资料
- 代码或交付素材（`sync` 时）：指定 commit / `git diff <base>...HEAD` / `git status` / 已验证 `workitems/*` / 三振与排障/回滚记录
- 项目宪章与索引：`.sdd/constitution.md`、`docs/wiki/INDEX.md`、`docs/wiki/overview.md`、`docs/wiki/lessons.md`、`docs/raw/INDEX.md`（若存在）
- 可选环境变量：`$SDD_GLOBAL_WIKI_DIR`（跨项目个人全局 Wiki；与单项目 `docs/wiki/` 解耦，仅可只读查阅通用模式或经用户确认后写入脱敏经验，严禁将本机绝对路径写入消费仓库）

---

## 单项目 `docs/wiki/` 结构与页面契约

### 目录体系（稳定两层、按需生长、不建空壳页）

```text
docs/
├── raw/                     # [按需] 项目级长期只读原料（第三方协议/规范；物理隔离于 Wiki 外）
│   └── INDEX.md             # 原料清单（SRC-xxx）
└── wiki/
    ├── INDEX.md             # [固定] 分区导航入口（无日期列，减少并行合并冲突）
    ├── overview.md          # [固定] L1 全局视角：项目定位 + 3–5 行核心业务主链路 + 业务域↔技术落点唯一主映射表
    ├── lessons.md           # [固定] 项目级返工/踩坑经验台账（observing → candidate → promoted）
    ├── business/            # [按需] 业务体系：glossary.md（跨域术语/状态）+ <domain>.md（域边界、规则、状态机、异常口径）
    ├── tech/                # [按需] 技术体系：architecture.md（系统拓扑与横切不变式）+ operations.md（构建/测试/部署/排障，兼容旧 environment.md）+ <module>.md
    ├── decisions/           # [按需] ADR（关键业务取舍与技术架构决策）
    ├── performance.md       # [按需] 性能专题索引（链接各 workitem 的实际复盘路径）
    └── diagrams/            # [按需] 复杂图源码与产物（按 .sdd/agent-routing.yaml 的 diagrams 配置，默认内联 Mermaid）
```

- **最小起步**：小型项目起步仅需 `INDEX.md` + `overview.md` + `lessons.md`；仅当业务域或技术模块具备独立阅读与维护价值时，才拆出 `business/<domain>.md` 或 `tech/<module>.md`（不预套 `domains/`/`modules/` 第三层，避免项目长大后中途搬家断链）。
- **老项目兼容**：仓库已有 `docs/` 或旧扁平 `docs/wiki/`（如 `architecture.md`、`environment.md`、`domain/`）时，**默认不强搬历史文件**；优先索引已有权威文档，再建精简 `overview.md` 补足跨文档映射；仅在用户显式要求整理目录时才迁移并同步仓内相对链接。

### 核心页面契约

1. **`docs/wiki/INDEX.md`**（仅保留「页面」与「摘要」两列，不放更新日期列，仅在增删移页或摘要变化时修改）：
   ```markdown
   # 项目知识库导航（Wiki Index）

   ## 一、全局总览
   | 页面 | 摘要 |
   |---|---|
   | `overview.md` | 项目定位、核心业务主链路与业务↔技术映射总表 |

   ## 二、业务体系（`business/`）
   | 页面 | 摘要 |
   |---|---|
   | `business/glossary.md` | 跨域统一术语与核心状态枚举 |
   | `business/order.md` | 订单生命周期、业务规则与异常口径 |

   ## 三、技术体系（`tech/`）
   | 页面 | 摘要 |
   |---|---|
   | `tech/architecture.md` | 系统分层边界、外部依赖与横切机制 |
   | `tech/operations.md` | 本地构建、测试、部署拓扑与排障入口 |

   ## 四、决策、经验与专题
   | 页面 | 摘要 |
   |---|---|
   | `lessons.md` | 返工与踩坑经验台账 |
   | `decisions/ADR-001-xxx.md` | 关键业务或架构取舍记录 |
   ```
2. **`docs/wiki/overview.md`**（控制在一至两屏内，承担全库唯一的业务↔技术主映射）：
   - **项目定位与边界**：一句话说明解决什么业务问题、服务对象及非目标；
   - **核心业务主链路**：3–5 行文字或精简流程图串联端到端主路径与关键异常分支；
   - **业务 ↔ 技术映射总表**：`业务域 | 核心职责 | 业务页 | 技术落点（模块页/源码目录） | 核心数据/契约指针 | 外部依赖`；
   - **全局约束与覆盖范围**：指向 `.sdd/constitution.md`、高危 `lessons.md`，对遗留项目如实标注已核实范围与 `[待补充]` 范围（严禁凭目录名猜测业务职责）。
3. **主题页极简页头**（不写冗余的层级、状态或手工日期；仅草稿、废弃或有争议时显式标注）：
   ```markdown
   # [域或模块名称]

   > 依据：相关源码路径 / `workitems/...` / `docs/raw/...`（`SRC-xxx`）
   > 关联：（按需）关联业务页、技术页或 ADR（关系以 `overview.md` 为主，不强迫反向维护全部调用方）
   ```
4. **内容铁律（业务写实、技术反抄写）**：
   - `business/*.md`：重点写域边界、业务规则（触发条件/判断逻辑/结果）、状态流转原因与异常/补偿口径；
   - `tech/*.md`：**严禁手抄源码片段、完整数据库表字段清单或完整 OpenAPI/Protobuf 明细**；只写系统边界与依赖拓扑、横切机制与不变式（鉴权、幂等、事务、缓存、并发约束）、构建/排障入口，以及指向权威源码、迁移脚本或接口定义文件的相对路径指针。

---

## 五大工作模式（互不重叠）

### 模式 1：`init`（初始化项目知识库）

- **轻量冷启动**（标准或扩展流缺少 `docs/wiki/INDEX.md`，或收尾确需新增知识时自动执行）：
  1. 快速扫描已有 `README.md`、`docs/` 与顶层结构，不耗时深挖全仓；
  2. 生成分区版 `docs/wiki/INDEX.md`（优先索引已有 `docs/` 权威文档）与空 `docs/wiki/lessons.md`，不阻塞主流程；后续首次 `sync` 能确认项目边界与至少一条有效业务↔技术映射时，自动渐进创建精简 `overview.md`。
- **完整初始化**（`wuxi-sdd-constitution` 联动或用户显式调用 `wuxi-sdd-wiki init`）：
  1. 尊重既有 `.sdd/constitution.md` 文档映射与已有 `docs/`，优先索引现成权威文档，避免制造两套文档；
  2. 按项目实际体量建立 `INDEX.md`、`overview.md`（标注已核实范围）、`lessons.md`，其余 `business/`、`tech/` 子页仅在确有独立阅读价值时按需创建，不建空壳页；未知部分标 `[待补充]`，禁止编造。

---

### 模式 2：`ingest`（摄取项目级原始资料）

仅用于导入**跨多个需求长期复用**的外部权威资料（第三方厂商 API/SDK 协议、行业规范、遗留系统说明书）。单次需求/修复资料留在 `workitems/{YYYYMMDD}-{slug}/inputs/`，不堆进 `docs/raw/`。

1. **固化只读快照至 `docs/raw/`**（不放入 `docs/wiki/`，严禁只留裸 URL；跨需求项目级 `ingest` 优先在基线或独立文档工作区执行；若在 feature 分支同步导入，合回基线时须重新核对 `docs/raw/INDEX.md` 的 `SRC-xxx` 编号唯一性并增量归并 `overview.md`，编号冲突时重排并同步引用）：
   - 在线文档（飞书/Wiki/Notion/网页）：拉取脱敏静态 Markdown 快照入 `docs/raw/{topic}-{slug}-v{ver}.md`（页头含 `Source-URL`、`Fetched-At`、`Source-Version`、`Sensitivity`，严禁事后篡改正文；同协议出新版本另存新文件，保留旧版并标明生效与替代关系）；
   - PDF / Office / 协议文件：提取可读 Markdown 摘要入 `docs/raw/`；大体积二进制（如 >5MB）与含敏感数据原件严禁入 Git（放 `.gitignore` 目录或外部存储，仅提交脱敏摘要与索引）；图片存 `docs/raw/assets/`。
2. **登记 `docs/raw/INDEX.md`**（工作区 `inputs/SOURCES.md` 沿用同表结构；引用时须带来源索引路径，避免与工作项 `SRC-001` 撞号）：
   ```markdown
   | ID | 名称 | 来源类型 | 原文位置 / URL | 拉取/导入日期 | 版本与状态 | 仓库内快照 |
   |---|---|---|---|---|---|---|
   | SRC-001 | 第三方支付渠道协议 v3.2 | 外部 PDF | 厂商对接群（原件未入库） | 2026-12-04 | 生效中 | `payment-api-v3.2.md` |
   ```
3. **提炼归并到 `docs/wiki/`**：提取已核实的长期业务规则入 `docs/wiki/business/`，技术约束与契约要点入 `docs/wiki/tech/`（遵循反抄写铁律），影响全局边界时更新 `overview.md`（若在 feature 分支内执行 `ingest`，先记录对 `overview.md` 的待更新要点，合回基线后再统一归并）；与现行代码冲突处标 `[待确认]` 交主对话请用户拍板。

---

### 模式 3：`query`（按任务分层只读检索）

同一范围只查询一次并复用结果；按任务复杂度决定读取深度，避免低风险小改动每次背负整套总览：

| 任务类型 | 推荐读取路径 |
|---|---|
| 新人接手、跨模块设计、标准/扩展流起步 | `INDEX.md` → `overview.md` → 1–3 篇相关 `business/` / `tech/` 页 + 相关 `lessons.md` |
| 已知模块局部修改、简易流小需求 | `INDEX.md` 对应分区 → 相关主题页 + 相关 `lessons.md`（允许不展开整份 `overview.md`） |
| 缺陷排查 | 相关模块/业务页 → `lessons.md` → 历史 `workitems/` 证据 |
| 核对第三方协议原文 | 相关主题页 → `docs/raw/INDEX.md` → 指定版本快照 |

- **事实核验优先级**（出现冲突时保留冲突并标 `[疑似过期]`，不盲信旧文档）：当前运行行为看源码/配置/实测，需求口径看有效规格与业务决策，第三方约定看指定版本 `docs/raw/`，线上生效版本看 `release.md` 部署与观察记录。
- **双视角输出**：返回精简的「业务约束 + 技术落点（模块/源码指针）+ 既有避坑提醒 + 疑似过期标注」。

---

### 模式 4：`sync`（统一交付收口：对账补录 · 定向归并 · 经验台账）

交付合回、阶段收尾、绕过 SDD 改完代码、或出现三振/Review P0/线上回滚时统一调用本模式（无对应内容即标跳过；**同一工作项重复执行必须幂等**，不得重复追加知识、重复累加经验次数或重复分配编号）。

#### 步骤 A：代码-文档对账与事后补录（无代码 diff 的纯复盘/回滚自动跳过）

1. **确定改动范围与反查**：合回前在基线记录原提交号（`<before_merge>`），合回后按 `<before_merge>..<after_merge>` 或本次功能分支相对原基线的完整范围（`git diff --stat <base_branch>...<feature_head>`）列出全部改动，禁止在快进合入多笔提交后仅凭单笔 `git show --stat` 漏审提交；若对尚未提交的工作区执行事后补录，同时核查 `git status --short` 及未暂存、已暂存改动（`git diff --stat`、`git diff --cached --stat`）。先查 `workitems/*/meta.yaml`，同时匹配 `workitems/*/sketch.md` 和 `workitems/*/spec.md`（已有草图直接复用，不因缺规格重复建项），再按项目文档映射核对 Wiki、README 与工程规则。
2. **搜不到关联 workitem → 事后回溯补录（`retrofit`）**：沿用 `protocol/SDD_PROTOCOL.md` 边界，不按文件数设门槛，不追认未执行的测试或审批：

   | 档位判断 | 触发条件 | 处理动作 |
   |---|---|---|
   | **无需补录（对应 L0）** | 纯错别字/注释/局部格式或内部重构，确认不改变业务行为、对外契约或执行指令（修改技能正文/规则不能凭 `.md` 后缀跳过） | 不建 workitem，仅在报告注明理由 |
   | **简易档回溯** | 有用户可感知行为、配置或规则变化，但沿用既有做法、无新设计取舍 | 补建 `meta.yaml`（含补判 `risk_level`）+ `sketch.md` |
   | **标准 / 扩展档回溯** | 涉及新业务规则、方案取舍、跨模块协调、跨发布方兼容或数据结构变更 | 补建 `meta.yaml` + `spec.md` + `plan.md` + `tasks.md`（涉库表补 `data-model.md`） |

   - 目录按 `workitems/{YYYYMMDD}-{feature-slug}/` 创建（消费仓已有 `FEAT-` 前缀则沿用）；日期取该改动**最后一次 commit 的日期**（未提交改动取当天）。
   - 回溯声明按文件格式写入顶部：Markdown 文件用 `> 本文档为代码完成后回溯补录，基于 <commit range / 当前工作区> 实际行为整理`，`meta.yaml` 用 `# 本文档为代码完成后回溯补录，基于 <commit range / 当前工作区> 实际行为整理`（禁止在 YAML 中写入 `>`）；无法还原的动机或指标标 `[待确认]`。
3. **打开核对与越界检查**：简易流核对 `sketch.md` 范围、AC、TEST 与证据；标准/扩展流核对 `spec.md` 与 `plan.md` File Map；有正式验收时查 `verify.md`。若代码违反 `.sdd/constitution.md` 红线，**立即停止**如实上报，不得用补文档美化掩盖。

#### 步骤 B：内容驱动定向归并（回答“改完后系统现在长什么样”）

- **并行合并防冲突**：feature 分支只记录本项知识增量；共享的 `INDEX.md`、`overview.md`、`lessons.md` 原则上在获准合回后的最新基线上统一增量归并。
- **渐进创建总览与老项目兼容**：只要仓库尚无 `docs/wiki/overview.md`（无论来自轻量冷启动还是旧版扁平 `docs/wiki/`），当本次 `sync` 已能确认项目边界与至少一条有效业务↔技术映射时，自动渐进创建精简 `overview.md`；若识别到老项目既有权威页（如 `docs/wiki/domain/<name>.md`、`docs/wiki/architecture.md`、`docs/wiki/environment.md`），**优先就地更新既有页并在 `overview.md` 索引它**，不在 `business/` 或 `tech/` 另建重复页面。
- **内容驱动更新规则**（无长期知识增量直接标「已核对，无增量」跳过）：

  | 文件 / 目录 | 仅在满足以下条件时更新 |
  |---|---|
  | `docs/wiki/business/*.md` | 长期业务规则、状态流转、角色流程、异常口径或跨域术语变化 |
  | `docs/wiki/tech/*.md` | 系统拓扑、横切机制/不变式、核心契约/数据边界或构建排障入口变化（严守反抄写铁律） |
  | `docs/wiki/overview.md` | 总览已表达的项目定位、核心主链路或业务↔技术映射关系发生变化 |
  | `docs/wiki/INDEX.md` | 新增、删除、移动页面，或页面摘要/导航关系变化（正文普通修订不动 `INDEX.md`） |
  | `docs/wiki/decisions/` | 产生值得保留理由的关键业务取舍或架构决策（ADR） |

- **合回与线上状态区分**：Wiki 默认描述主干已合入实现；若主干已合入但生产未发或发生灰度回滚，引用 `release.md` 注明生效版本，不把“已合并”等同于“线上已生效”。
- **性能复盘索引**：按 `protocol/PERFORMANCE.md` 从本项 `verify.md` 找到实际复盘路径（默认 `evidence/README.md`）。若项目尚未初始化 `docs/wiki/INDEX.md`（如简易流首次产出性能复盘），先轻量冷启动创建最小 `docs/wiki/INDEX.md` 与 `docs/wiki/lessons.md` 再登记。主题页提炼适用结论、边界与取舍，按工作项和目标相对链接各自复盘并保留历史入口，不重抄逐轮数字；条目少时可列在 `INDEX.md`，增多后收敛到性能专题索引页 `docs/wiki/performance.md` 并由 `INDEX.md` 指向。
- **区分知识晋升与原料晋升**：绝大多数需求只需将确认过的长期规则归并到 `docs/wiki/`（知识晋升），不把整份当期 PRD 移入 `docs/raw/`；仅当 `workitems/<id>/inputs/` 中包含跨需求长期复用的外部权威协议时，才登记一份副本到 `docs/raw/` 与 `docs/raw/INDEX.md`（原料晋升，**不移动或删除原工作项中已冻结的快照**）。
- **代码疑似偏离规格**：不擅自改代码或篡改 Wiki 合理化偏差，登记到 workitem Open Questions / 待处理并标 `[待确认]` 交主对话请用户拍板。

#### 步骤 C：经验台账与晋升闸门（回答“做这件事踩了什么坑”）

无典型返工、三振或线上异常时直接跳过；否则沉淀到项目级 `docs/wiki/lessons.md`：

1. **提炼具体模式**：从返工、三振日志（`verify-failures.md`）、异常复盘（`evidence/reproduction.md`）、性能复盘（`evidence/README.md` 或等价复盘）、Review P0 或线上回滚中提炼 1–3 条指向具体模块/文件/根因及下次回归检查点的模式。
2. **去重累加（幂等）**：检查 `来源 Workitems` 是否已登记本工作项（已登记则不重复累加）；已有相似模式则 `命中次数 + 1` 并追加来源，首次出现记 `命中次数 = 1`、作用域（`局部` / `模块级:<模块>` / `项目级`）与状态 `observing`。
3. **晋升闸门**（阈值优先读 `.sdd/agent-routing.yaml` 的 `policies.lesson_promote_threshold` 或 `.sdd/constitution.md`，默认 3 次）：
   - `observing`（`count < 阈值` 且非高危）：仅记台账，不改宪章；
   - `candidate`（命中 ≥ 阈值，或单次高危事故/数据损坏/越权/回滚）：向主对话输出晋升评估建议交人工拍板；
   - `promoted`（人工确认固化）：模块特性归入 `docs/wiki/business/<domain>.md` 或 `docs/wiki/tech/<module>.md`，通用红线入 `.sdd/constitution.md`；
   - `dismissed`：一次性偶发或已随重构淘汰，归档不再提醒。

```markdown
# 项目经验与返工台账（Lessons Ledger）

> 晋升阈值：默认同类问题跨 workitem 命中 ≥ 3 次，或单次高危事故/回滚，由人工评估决定是否晋升至对应 Wiki 页或 `.sdd/constitution.md`。

| ID | 模式 / 返工点 | 作用域 | 命中次数 | 来源 Workitems | 状态 | 处置 / 晋升去向 |
|---|---|---|---|---|---|---|
| L-001 | 示例：接口新增枚举未同步前端映射 | 模块级:order | 2 | `workitems/20261201-order`, `workitems/20261203-refund` | observing | 满 3 次评估是否入 `docs/wiki/business/order.md` |
```

---

### 模式 5：`lint`（知识库、原料与台账巡检）

明确区分**确定性错误**与**语义提醒**输出巡检报告，可自动修复的索引/断链经确认后更新：

- **确定性错误 / 阻断**：
  - 断链：引用的源码路径、相对链接、`docs/raw/` 与 `workitems/` 路径不存在；
  - 索引与编号异常：未列入 `docs/wiki/INDEX.md` 的孤儿页、未列入 `docs/raw/INDEX.md` 的孤儿原料文件、`docs/raw/INDEX.md` 中重复的 `SRC-xxx` 编号；
  - 路径与安全违规：出现本机绝对路径（`/Users/...`、`/home/...`、`~/...`）、明文密钥/口令、误提交大体积或未脱敏敏感原件。
- **语义提醒（非阻断）**：
  - 过时与漂移：`依据`（及旧版页头 `Sources`）中指向的源码近期有变更或近期合入的 `workitems/` 已覆盖旧规则，提示定向复核；
  - 全局视角缺口：`overview.md` 映射表遗漏已拆出的业务/技术主题页，或 `tech/` 页面出现手抄大段表字段/接口明细的倾向；
  - 待晋升提醒：`docs/wiki/lessons.md` 中所有 `candidate` 或已达阈值尚未评估的条目。

---

## 质量门禁与通用约束

- 必须实际读取目标文档再下「一致」结论，禁止凭文件名猜测；发现违反 `.sdd/constitution.md` 的代码改动立即停止上报。
- 严禁把 `docs/raw/` 外部原始资料塞进 `docs/wiki/`；`ingest` 禁止只留裸 URL 或篡改已固化原文；严禁在 `tech/` 抄写大段代码/完整表字段/完整 API 定义。
- `sync` 必须幂等，严禁跳过人工评估直接把 `count = 1` 的非高危局部返工写进 `.sdd/constitution.md`。
- 不重新设计业务需求（需求变更或外部改版走 `wuxi-sdd-change-control`）；不确定项标 `[NEEDS CLARIFICATION: ...]` 或 `[待确认]`。
- 仓库内引用一律相对路径，禁止本机绝对路径、会话 UUID 与明文密钥；跨项目 `$SDD_GLOBAL_WIKI_DIR` 写入须脱敏并获用户确认；未获授权不自动 commit。
