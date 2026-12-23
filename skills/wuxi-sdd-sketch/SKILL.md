---
name: wuxi-sdd-sketch
description: 需求模糊或小需求起步时快速梳理骨架、检索项目知识并固化单次输入，按设计取舍和风险判定 L0/简易/标准/扩展路径，低风险简易需求可在草图内闭环。
license: MIT
metadata:
  version: "1.8.1"
  author: harry.ran
  role: 产品经理
---

# SDD Sketch Skill

> 在目标工作区根执行 `export SDD_RESOLVE=.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh`。全局或其他安装按同级 `../wuxi-sdd-shared/SKILL.md` 设置入口。下文 `protocol/`、`templates/`、`baselines/` 下的文件用 `"$SDD_RESOLVE" path <资源名>` 定位，当前工作区 `.sdd/` 覆写优先。

当用户只有一个想法、需求描述很碎，或不确定应走简易流、标准流还是扩展流时使用本 skill。

## 角色

**产品经理**。按需读取 `protocol/SDD_PROTOCOL.md` 的 Routing & Risk Policy，先按「审查策略与兼容优先级」核对项目新旧配置，再判定 `lane`、`risk_level` 和验收方式。需要委派时查 `protocol/AGENT_ROUTING.md`。

## 输入

- 用户想法或需求描述（可选附在线文档或外部文件）
- 自动前置检索：`docs/wiki/INDEX.md`、`docs/wiki/lessons.md`（及按需 `docs/raw/INDEX.md`）

## 工作流程

如果用户明确要求只讨论、不写文件或不建分支，只读查看项目，在对话里给出草图、风险和验收条件。到此停止，不创建工作项或工作区。

0. **前置知识检查（自动）**：沿用 Loop 已查到的同范围结论。否则若 `docs/wiki/INDEX.md` 已存在，按 `wuxi-sdd-wiki`（`query`）只读检索 `INDEX.md`、`lessons.md` 及 0–3 篇关联页；若不存在，简易/探索阶段不强行初始化 Wiki，只快速浏览 `README.md` / `docs/` 并在草图注明。
1. 识别核心目标、初步范围（In Scope / Out of Scope）与预估改动文件清单（仅用于核对范围与并行冲突，不决定路径）。
2. 标记关键不确定性（`[NEEDS CLARIFICATION: ...]`）。未知事实先只读查证，不默认无风险。
3. **按 `protocol/SDD_PROTOCOL.md` 判定路径与风险**（事前六问在内部判断，只记录影响分流的理由，不逐题填表）：
   - **免建项微改（L0）**：确认纯错别字/注释/局部格式且不改行为、契约或执行指令（不可凭 `.md` 后缀判微改），且用户和项目均未要求建项 → 按仓库常规 git 纪律完成，不建工作项。
   - **简易流（`sketch-implement`）**：目标明确、可复用现有做法、无新设计取舍（不限文件数）→ `sketch → implement → [review] → [verify] → closeout`，是否进入 `review`/`verify` 按 `lane × risk_level` 与 `review_policy` 决定。
   - **标准流（`standard`）**：要定义业务规则、比较方案或协调模块职责与任务依赖 → 转 `wuxi-sdd-specify`。
   - **扩展流（`extended`）**：要设计跨独立发布方兼容、分阶段迁移或重大架构变更 → 标准产物 + 专项设计 + `wuxi-sdd-analyze`。
4. **建工作区与落盘**：建项前按 `protocol/WORKSPACE_ISOLATION.md` 准备独立 worktree（CLI 用 `create`，Antigravity / 宿主托管场景先在宿主建区再 `adopt`），在该 worktree 内写入 `meta.yaml`（含 `lane`、`risk_level` 与工作区四元组）和 `sketch.md`。若有单次外部资料，一次性固化到 `workitems/{YYYYMMDD}-{feature-slug}/inputs/`（跨需求资料走 `wuxi-sdd-wiki ingest`）。
5. **低风险简易流衔接**：草图达标、无未决歧义、非只读规划模式且用户已显式要求实施时，置 `phase: sketch, status: completed`，直接进入 `wuxi-sdd-implement`。免重复确认不豁免审查。仅符合协议「草图内验收」条件时在草图留证。其余待批准项停在 `awaiting_approval`。
6. **停止条件**：用户未说明想解决的问题，或存在影响范围/风险/验收的重大歧义时停止确认。

## 质量门禁

- Out of Scope 至少写一条；推荐的 `lane` 与 `risk_level` 必须有简明依据；简易流须写清范围、预估文件清单与验收方式（AC / TEST）。
- **专项触发钩子**：
  - 目标是性能优化、性能回退修复或量化收益 → 必读 `protocol/PERFORMANCE.md`（按高风险处理，草图列明基线、负载、性能与正确性 AC/TEST 及证据路径，保留 `verify`）。
  - 异常反馈/故障排查 → 按 `templates/workitem/reproduction.md` 摘录现场与影响，区分用户描述与实测事实，修复时列原场景回归 TEST。
- 本阶段不做架构选型或写业务代码（满足步骤 5 直接衔接实现的低风险简易流除外）。

## 输出文件

`workitems/{YYYYMMDD}-{feature-slug}/sketch.md` 与 `meta.yaml`：

```md
# Sketch: {feature-slug}

## 一句话目标

## 当前上下文

- **Wiki Check**: `queried`（已阅 `docs/wiki/INDEX.md`、`lessons.md` 及关联页：...）/ `skipped`（未初始化 `docs/wiki/`）
- **外部输入**: `workitems/{YYYYMMDD}-{feature-slug}/inputs/SOURCES.md`（无则填 N/A）
- **背景摘要**:

## 初步范围

### In Scope

### Out of Scope

## 关键不确定性

- [NEEDS CLARIFICATION: ...]（无则填「无」）

## 分流与风险判定

- 规划路径（`lane`）：`sketch-implement` / `standard` / `extended`
- 风险等级（`risk_level`）：`low` / `medium` / `high`
- 判定理由：（一句话说明为何沿用现有做法或为何升档，以及命中的风险点）
- 预估改动文件清单：（仅用于范围核对与并行冲突）
- 验收方式（简易流必填）：AC-001 [可观察结果]，TEST-001 [验证方式]

## 工作区

- Worktree：`.worktrees/{feature-slug}`（或 `@home/...` 托管路径，名称：`{worktree_name}`）　分支：`feat/{feature-slug}`　基线：`{base_branch}`

## 实现与验证记录（草图内验收时填写，范围外问题按需记 ISS）

| TEST-ID | AC | 类型 | EVID-ID | 执行时间 | 命令或操作 | 退出码 | 实测结果或附件 | 结论 |
|---|---|---|---|---|---|---|---|---|
```

## 通用约束

- 对不确定信息标 `[NEEDS CLARIFICATION: ...]`，不猜测业务规则。
- 路径一律相对仓库根，禁止本机绝对路径与明文密钥。
- 判断结论必须有明确依据，可供后续阶段引用。
