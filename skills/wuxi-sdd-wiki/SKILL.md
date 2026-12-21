---
name: wuxi-sdd-wiki
description: >-
  项目级活知识库、原始资料摄取与交付统一收口（Living Wiki + Raw Inputs + Unified Sync）：
  贯穿 SDD 首尾（内置自动挂载，亦可显式单独调用）；维护项目级只读原料池 docs/raw/、现状真相快照 docs/wiki/ 与 INDEX.md、
  以及项目级返工踩坑台账 docs/wiki/lessons.md；提供 init / ingest / query / sync / lint 五大互不重叠模式，
  将代码-文档对账补录、Wiki 归并、原料晋升与经验台账合并为单一 sync 收口入口，可选衔接跨项目全局 Wiki（$SDD_GLOBAL_WIKI_DIR）。
  Use when 初始化项目 wiki、导入外部或在线参考资料、查项目架构/领域文档、实现与文档一致性检查、更新过期文档、补写 SDD 文档、同步知识库、迭代复盘与经验沉淀、巡检 wiki 断链与待晋升条目。
license: MIT
metadata:
  version: "2.3.1"
  author: harry.ran
  role: 知识库与文档治理专员
---

# SDD Wiki Skill（活知识库 · 原料摄取 · 统一收口）

> 在目标工作区根执行 `export SDD_RESOLVE=.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh`。全局或其他安装按同级 `../wuxi-sdd-shared/SKILL.md` 设置入口。下文 `protocol/`、`templates/`、`baselines/` 下的文件用 `"$SDD_RESOLVE" path <资源名>` 定位，当前工作区 `.sdd/` 覆写优先。

贯穿 SDD 生命周期首尾的知识与文档治理中枢：**默认内置挂载在核心流程首尾自动触发，同时支持随时显式单独调用**。统一管理项目级原料、当前真相快照与跨工作区经验台账，避免知识散落在几十个历史 workitem 中失活。

## 五层资产分工

| 层次 | 目录 / 文件 | 性质 | 维护原则 |
|---|---|---|---|
| **原始输入（Raw Inputs）** | 项目级：`docs/raw/`（含 `INDEX.md`）<br>工作区级：`workitems/{YYYYMMDD}-{slug}/inputs/`（含 `SOURCES.md`） | 不可篡改的外部/在线原始材料快照与来源清单 | 项目级跨需求长期资料走 `wuxi-sdd-wiki (ingest)`；单次需求/修复资料在 Phase A 入口一次性固化，下游只读；外部改版走 `wuxi-sdd-change-control` |
| **变更流水（Delta）** | `workitems/{YYYYMMDD}-{slug}/` | 按需求切片的不可变历史记录 | 随 feature 分支演进与归档；缺失时按门槛回溯补录 |
| **现状真相（Living Wiki）** | `docs/wiki/`（含 `INDEX.md`） | 按模块/主题组织的**最新现状快照** | 增量覆盖更新现状，不堆叠流水；开工前自动 `query` 导航 |
| **经验台账（Lessons）** | `docs/wiki/lessons.md` | **项目级**返工/踩坑观察池 | 跨 workitem 累加计数；仅达阈值或高危且经人评估后才晋升 |
| **工程红线（Constitution）** | `.sdd/constitution.md` | 简短、高频、每次必读的全局硬约束 | 只接纳经评估晋升的通用红线，防止局部偶发踩坑污染全局 |

## 双通道触发机制

- **内置自动触发（默认，无需用户每次手动喊）**：
  - **项目启动**：`wuxi-sdd-constitution` 初始化时联动触发 `init` 建立最小骨架；
  - **开工前置**：`wuxi-sdd-sketch` / `wuxi-sdd-specify` / `wuxi-sdd-plan` / `wuxi-sdd-loop` Phase A 自动执行 `query`（标准流/扩展流/`wuxi-sdd-loop` 发现尚未初始化 `docs/wiki/INDEX.md` 时自动轻量冷启动 `init`；简易流不强制初始化）；
  - **交付收尾**：`wuxi-sdd-loop` Phase D、`wuxi-sdd-verify` 合回后、`wuxi-sdd-release-review`（`stable` 或 `rollback`）自动衔接统一收口 `sync`。
- **显式独立调用**：老项目深度初始化 `init`、导入项目级外部资料 `ingest`、纯查询项目现状 `query`、绕过 SDD 改完代码后的事后补录或专项复盘 `sync`、定期巡检 `lint`。

## 角色与会话分工

**知识库与文档治理专员**（按 `.sdd/agent-routing.yaml` 的 `docs` / `wuxi-sdd-wiki` 路由执行，见 `protocol/AGENT_ROUTING.md`）：只忠实反映已验证事实、原始输入快照与代码现状，不重新设计需求，对编造背景、篡改原文、掩盖越界改动零容忍；涉及宪章晋升或疑似偏离规格的拍板交由主对话请用户确认。

## 输入

- 操作模式：`init` | `ingest` | `query` | `sync`（统一涵盖对账补录、Wiki 归并、原料晋升与经验台账登记）| `lint`（未指定时根据意图自动判断）
- 外部/在线资料（`ingest` 时）：飞书/Wiki/Notion/Issue/网页链接、第三方协议/PDF/Office 文件、架构图或旧系统说明
- 代码或交付素材（`sync` 时）：指定 commit / `git diff <base>...HEAD` / `git status` / 已验证 `workitems/*` / 三振与排障/回滚记录
- 项目宪章与索引：`.sdd/constitution.md`、`docs/wiki/INDEX.md`、`docs/wiki/lessons.md`、`docs/raw/INDEX.md`（若存在）
- 可选环境变量：`$SDD_GLOBAL_WIKI_DIR`（跨项目个人全局 Wiki 目录；仅可只读查阅通用模式或经用户确认后写入**脱敏**经验，**严禁把展开后的本机绝对路径或公司敏感信息写入消费仓库**）

---

## 五大工作模式（互不重叠）

### 模式 1：`init`（初始化项目知识库骨架）

支持两档初始化深度，按调用场景自动选择：

- **轻量冷启动**（供 `wuxi-sdd-specify` / `wuxi-sdd-plan` / `wuxi-sdd-loop` 首次发现无 `docs/wiki/INDEX.md` 时自动执行）：
  1. 只快速扫描仓库已有 `README.md`、`docs/` 目录与顶层结构，不耗时全仓深挖；
  2. 生成最小 `docs/wiki/INDEX.md`（收录已有 `docs/` 导航）与空 `docs/wiki/lessons.md`，不阻塞当前需求流程，并提示用户后续可显式执行 `wuxi-sdd-wiki init` 深度补齐架构/领域页。
- **完整初始化**（`wuxi-sdd-constitution` 联动或用户显式调用 `wuxi-sdd-wiki init`）：
  1. 检查消费仓库既有 `docs/` 目录，**尊重已有结构**，不强行搬迁既有文档，而是通过 `docs/wiki/INDEX.md` 建立统一导航。
  2. 按项目实际裁剪创建最小可用骨架（不建空壳页）：
     ```text
     docs/raw/
     └── INDEX.md          # 按需建立：项目级跨需求只读原料清单（SRC-xxx）

     docs/wiki/
     ├── INDEX.md          # 唯一入口索引：主题、一句话摘要、路径、最后更新日期
     ├── lessons.md        # 项目级返工/踩坑经验台账（observing → candidate → promoted）
     ├── architecture.md   # 系统边界、模块依赖、技术栈与主数据流
     ├── environment.md    # 本地开发、构建、测试与环境拓扑速查（不含密钥）
     ├── glossary.md       # 领域术语与核心状态枚举字典
     ├── domain/           # 按核心业务域拆分（如 domain/order.md）
     ├── decisions/        # 关键架构决策记录（ADR）
     └── diagrams/         # 按需存放架构/拓扑图及源码脚本（按 .sdd/agent-routing.yaml 的 diagrams 配置：默认文档内联 Mermaid，有匹配画图技能且满足触发条件时落盘于此）
     ```
  3. 仅提炼已从仓库验证的事实，未知部分标 `[待补充]`，禁止编造。

---

### 模式 2：`ingest`（摄取项目级原始资料）

用于导入**跨多个需求长期复用**的权威资料（第三方厂商 API/SDK 协议、行业规范、遗留系统说明书、公司级领域总览、全局设计规范）。仅服务于单次需求/修复的 PRD/截图/日志应由 Phase A 入口技能固化在 `workitems/{YYYYMMDD}-{slug}/inputs/`，不堆进项目级 `docs/raw/`。

1. **按形态固化为只读快照**（平台/工具解耦：环境已安装对应技能如 `lark-doc` / `lark-wiki` / `figma` 时协同拉取；无对应工具或权限受限时，降级为引导用户导出/粘贴关键段落盘，**严禁只留裸 URL**）：

   | 材料形态 | 仓库内落盘方式 | 强制纪律 |
   |---|---|---|
   | **在线文档**（飞书 / Wiki / Notion / Issue / 网页） | 拉取静态 Markdown 快照写入 `docs/raw/{topic}-{slug}.md` | 文件头必填 `Source-URL`、`Fetched-At`、`Source-Version`、`Sensitivity`；严禁后续手工篡改快照正文 |
   | **办公与协议文件**（PDF / DOCX / XLSX / PPTX） | 提取可读 Markdown 摘要/正本写入 `docs/raw/{topic}-{slug}.md` | 小且非涉密纯文本/协议 JSON/CSV 可直接入库；大体积二进制（如 >5MB PDF/PPT/录屏）放 `.gitignore` 本地目录或团队外部存储，仓库仅提交提取稿与索引 |
   | **图片 / 原型 / 架构图** | 存 `docs/raw/assets/` | 在 `docs/raw/INDEX.md` 给每张图配一句用途说明 |
   | **含敏感信息材料**（客户真实数据 / 带凭证日志） | **严禁原件进 git** | 必须先脱敏再留摘要，原件放 `.gitignore` 目录，且禁止出现本机绝对路径 |

2. **登记统一来源清单 `docs/raw/INDEX.md`**（工作区级 `inputs/SOURCES.md` 沿用同一表结构）：
   ```markdown
   | ID | 名称 | 来源类型 | 原文位置 / URL | 拉取/导入日期 | 版本/备注 | 仓库内快照 |
   |---|---|---|---|---|---|---|
   | SRC-001 | 第三方支付渠道协议 v3.2 | 外部 PDF | 厂商对接群（原件未入库） | 2026-12-04 | 已提取接口与错误码 | `payment-api-v3.2.md` |
   ```
3. **提炼归并到 `docs/wiki/`**：
   - 从已固化的 `docs/raw/` 快照中提炼经确认的长期约束（接口契约、术语、业务边界、架构约定），覆盖归并到 `docs/wiki/` 对应主题页，并在页头 `Sources` 注明 `docs/raw/...`（`SRC-xxx`）溯源链接；
   - 原文有模糊或与现行代码冲突之处标 `[待确认]`，交主对话请用户拍板。

---

### 模式 3：`query`（开工前 / 按需只读检索）

供 `wuxi-sdd-sketch` / `wuxi-sdd-specify` / `wuxi-sdd-plan` / `wuxi-sdd-loop` Phase A 自动前置调用，或用户随时提问查现状：

1. 先只读 `docs/wiki/INDEX.md` 与 `docs/wiki/lessons.md`（重点看相关模块已晋升 `promoted` 或待评估 `candidate` 避坑条目）；如涉及外部协议或长期规范，一并扫一眼 `docs/raw/INDEX.md`。
2. 按需打开 **1–3 个最相关主题页**（不盲目通读全库），输出精简的「现状摘要 + 既有避坑提醒 + 关联源码/原料/历史 workitem 路径」。
3. 若发现 Wiki 描述与现行代码疑似冲突，标 `[疑似过期]` 并提示在收尾 `sync` 时修正。

---

### 模式 4：`sync`（统一交付收口：对账补录 · 现状归并 · 经验台账）

交付合回、阶段收尾、绕过 SDD 直接改完代码、或出现三振/Review P0/线上回滚时，**统一只调用这一个模式**，内部按产出物去向自动过三步（无对应内容即标跳过，不再让用户纠结选哪一种收尾模式）：

#### 步骤 A：代码-文档对账与事后补录（无代码 diff 的纯复盘/回滚场景自动跳过）

1. **确定改动范围与反查**：
   - 运行 `git diff --stat` / `git show --stat` 列出改动文件与模块；
   - 反查关联 `workitems/*/spec.md`、`docs/wiki/INDEX.md`、`docs/`、`README.md`、`AGENTS.md`（参考 `.sdd/constitution.md` 自定义文档映射；未声明时按构建/环境、数据模型、API 契约、业务规则、新增依赖五类通用匹配）。
2. **若搜不到任何关联 workitem → 事后回溯补录（`retrofit` 子流程）**：
   先过量级门槛，不对琐碎改动无脑补文档：

   | 档位判断 | 触发条件 | 处理动作 |
   |---|---|---|
   | **无需补录** | 纯内部重构/样式微调/变量重命名/单本地便利配置，无业务行为变化且无外部依赖方 | 不建 workitem，仅在报告注明理由 |
   | **简易档回溯** | 改动 ≤ 3 文件、无库表或跨服务变更，但有用户可感知行为或线上配置变化 | 补建 `meta.yaml` + `spec.md`（反推 FR/AC 与实现说明） |
   | **标准 / 扩展档回溯** | 多模块 / 跨服务 / 数据结构变更 | 补建 `meta.yaml` + `spec.md` + `plan.md` + `tasks.md`（涉库表补 `data-model.md`） |

   - 目录按 `workitems/{YYYYMMDD}-{feature-slug}/` 创建（消费仓已有 `FEAT-` 前缀则沿用）；日期取该改动**最后一次 commit 的日期**（未提交改动取当天）。
   - 所有回溯文件顶部必须注明：`> 本文档为代码完成后回溯补录，基于 <commit range / 当前工作区> 实际行为整理`。
   - 只写代码与对话可证实的事实，无法还原的动机或指标一律标 `[待确认]`。
3. **实际打开核对与越界检查**：
   - 逐条核对 `spec.md`（FR/AC）、`plan.md` File Map、`verify.md` 证据以及 `docs/`、`docs/wiki/` 中的接口、字段、流程、命令；
   - **越界检查**：若发现代码改动本身违反 `.sdd/constitution.md`（如越界依赖、硬编码密钥、未授权改动锁定技术栈），**立即停止**，如实上报违规点，不得用补文档美化掩盖。

#### 步骤 B：现状真相归并与原料晋升（回答“改完后系统现在长什么样”）

- **一致且无新真相**：注明「已核对，无 Wiki 增量」；
- **文档滞后 / 引入新真相**：更新受影响的 `workitems/` 与 `docs/`，并将**长期有效的新真相**（生效的业务规则、表结构约束、接口边界、排障命令、ADR）**覆盖归并**到 `docs/wiki/` 对应页（页头更新 `Last-Updated` 与 `Sources`，页尾演进记录追加一行来源链接，同步维护 `INDEX.md`；不把过程噪音堆进 Wiki）；
- **工作区原料按需晋升**：检查当前 `workitems/<id>/inputs/`，若其中包含跨需求长期复用的权威资料（如新对接的第三方协议），将其摘要/快照归档登记到 `docs/raw/` 与 `docs/raw/INDEX.md`；
- **代码疑似偏离规格**：不擅自改代码或重写需求，登记到对应 workitem 的 Open Questions 或 `tasks.md` 待处理，标 `[待确认]` 交主对话请用户拍板。

#### 步骤 C：经验台账与晋升闸门（回答“做这件事踩了什么坑”）

若本次过程顺利无典型返工、三振或线上异常，直接标「无新增经验条目」跳过；否则按以下规则沉淀到项目级 `docs/wiki/lessons.md`：

1. **提炼模式（只记具体事实）**：从本次返工、三振日志（`verify-failures.md`）、Review P0 问题、线上回滚或 AI 协作失效中提炼 1–3 条具体模式（必须指向具体模块/文件/根因，禁止写「整体良好」「多注意测试」等空话）。
2. **检索项目级台账 `docs/wiki/lessons.md` 去重累加**：
   - 已有相似模式 → 将 `命中次数` 加 1，在 `来源 Workitems` 追加本次 workitem 路径；
   - 首次出现 → 新增条目，`命中次数 = 1`，标注作用域（`局部` / `模块级:<模块>` / `项目级`），默认状态设为 `observing`。
3. **晋升闸门（Promotion Gate）**：
   读取阈值（优先 `.sdd/agent-routing.yaml` 的 `policies.lesson_promote_threshold` 或 `.sdd/constitution.md`，默认 **3 次**）：

   | 状态 | 触发条件 | 动作 |
   |---|---|---|
   | `observing`（观察中） | `count < 阈值` 且非高危 | **仅登记在 `docs/wiki/lessons.md`**，不改 `.sdd/constitution.md` 或通用模板 |
   | `candidate`（待评估） | 同类问题跨 workitem 命中 **≥ 阈值**，或单次造成高危事故/数据损坏/安全越权/线上回滚 | 标为 `candidate`，向主对话输出**晋升评估建议**，交由业务/技术负责人拍板 |
   | `promoted`（已晋升） | 人工评估确认需要固化 | 按作用域精准分流：<br>• 模块/环境特性 → 写入 `docs/wiki/<模块>.md`（不塞进全局宪章）；<br>• 通用工程红线/流程缺口 → 写入 `.sdd/constitution.md` 或对应模板 |
   | `dismissed`（已归档） | 评估属一次性偶发或已随重构淘汰 | 标为 `dismissed`，后续不再提醒 |

`docs/wiki/lessons.md` 标准表结构：

```markdown
# 项目经验与返工台账（Lessons Ledger）

> 晋升阈值：默认同类问题跨 workitem 命中 ≥ 3 次，或单次高危事故/回滚，由人工评估决定是否晋升至模块 Wiki 或 `.sdd/constitution.md`。

| ID | 模式 / 返工点 | 作用域 | 命中次数 | 来源 Workitems | 状态 | 处置 / 晋升去向 |
|---|---|---|---|---|---|---|
| L-001 | 示例：接口新增枚举未同步前端映射 | 模块级:order | 2 | `workitems/20261201-order`, `workitems/20261203-refund` | observing | 满 3 次评估是否入 `docs/wiki/domain/order.md` |
```

---

### 模式 5：`lint`（知识库、原料与台账巡检）

1. 检查 `docs/wiki/`、`docs/raw/` 与各自 `INDEX.md`：
   - **断链检查**：引用的源码路径、相对链接、`docs/raw/` 与 `workitems/` 路径是否存在；
   - **索引对齐**：是否存在未列入 `INDEX.md` 的孤儿页或孤儿原料，或 `INDEX.md` 指向失效路径；
   - **过时与冲突**：对比近期合入的 `workitems/`，标出已被覆盖但未更新的页面；
   - **待晋升提醒**：扫描 `docs/wiki/lessons.md` 中所有 `candidate` 或已达阈值尚未评估的条目，汇总提醒人工拍板；
   - **路径与安全检查**：确认无本机绝对路径（`/Users/...`、`/home/...`、`~/...`）、无明文密钥/口令、无误提交的大体积/未脱敏二进制原件。
2. 输出巡检报告，可自动修复的索引/断链经确认后更新。

---

## 质量门禁

- 必须实际读取目标文档再下「一致」结论，禁止凭文件名猜测。
- 发现违反 `.sdd/constitution.md` 的代码改动必须停止上报，不得补文档合理化。
- 回溯补录必须顶部声明回溯来源，只写已验证事实，不编造历史背景或指标。
- `ingest` 禁止只留裸外部 URL 而不留静态快照或来源摘要；禁止篡改已固化的 `docs/raw/` 原文。
- `sync` 步骤 C 严禁跳过人工评估直接把 `count = 1` 的非高危局部返工写进 `.sdd/constitution.md`。
- 仓库内所有引用均为相对路径，禁止本机绝对路径、会话 UUID 与明文密钥。

## 输出文件

- `docs/raw/INDEX.md` 及项目级原料快照（`ingest` 或 `sync` 原料晋升时）
- `docs/wiki/INDEX.md`、`docs/wiki/lessons.md` 及对应主题页（`docs/wiki/*.md`）
- `sync` 模式下受影响的 `workitems/*`、`docs/**`、`README.md` 等（按实际需要）
- 对话输出四类汇总（新建 / 更新 / 已核对无需变更 / 待确认或待晋升）

## 通用约束

- 不重新设计业务需求（需求变更或外部文档中途改版走 `wuxi-sdd-change-control`）。
- 对不确定信息标记 `[NEEDS CLARIFICATION: ...]` 或 `[待确认]`，不要假设。
- 跨项目全局 Wiki 仅通过 `$SDD_GLOBAL_WIKI_DIR` 环境变量交互，写入前必须脱敏并获用户确认，且不把本机路径写入消费仓库。
- 每次归并、摄取与台账条目必须保留 `workitems/`、`docs/raw/` 或 commit 溯源链接。
- 提交遵循仓库约定（未获用户授权不自动 commit）。
