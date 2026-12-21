---
name: wuxi-sdd-sketch
description: 需求模糊时快速梳理骨架、自动检索项目知识库并固化单次外部输入，判断是否走简易流、标准流或扩展流，给出下一步推荐路径。
license: MIT
metadata:
  version: "1.6.1"
  author: harry.ran
  role: 产品经理
---

# SDD Sketch Skill

> 在目标工作区根执行 `export SDD_RESOLVE=.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh`。全局或其他安装按同级 `../wuxi-sdd-shared/SKILL.md` 设置入口。下文 `protocol/`、`templates/`、`baselines/` 下的文件用 `"$SDD_RESOLVE" path <资源名>` 定位，当前工作区 `.sdd/` 覆写优先。

当用户只有一个想法、需求描述很碎，或不确定是否需要走完整 SDD 流程时使用本 skill。

## 角色

**产品经理**（遵循 `protocol/AGENT_ROUTING.md`：轻交互可直接主对话沟通，复杂背景梳理可派子对话起草后由主对话向用户确认）：在进入正式 SDD 流程之前，快速识别需求骨架和复杂度。职责是梳理已知目标、边界和关键不确定性，判断应走简易流、标准流还是扩展流，并给出可操作的下一步建议。

## 输入

- 用户的粗糙想法或需求描述（哪怕只有一句话）
- 可选：在线文档链接（飞书 / Wiki / Figma / 网页）或外部文件（PRD / PDF / Excel / 截图 / 旧系统说明）
- 自动前置检索：`docs/wiki/INDEX.md`、`docs/wiki/lessons.md`（及按需 `docs/raw/INDEX.md`）

## 工作流程

如果用户明确要求只讨论、不写文件或不建分支，只读查看项目，在对话里给出草图、风险和验收条件。到此停止，不创建工作项或工作区。

0. **内置前置知识检查（自动，无需用户先手动喊 `wuxi-sdd-wiki`）**：
   - 若 `docs/wiki/INDEX.md` 已存在 → 自动按 `wuxi-sdd-wiki`（`query`）规则只读检索 `INDEX.md`、`lessons.md`（相关避坑条）及 0–3 篇关联主题页；
   - 若 `docs/wiki/INDEX.md` 不存在 → 简易/探索阶段不强行初始化整套 `docs/wiki/` 目录，只快速浏览现有 `README.md` / `docs/` 并在 `sketch.md` 标明「未初始化 `docs/wiki/`，进入标准流或后续可运行 `wuxi-sdd-wiki init`」。
1. 识别核心问题和粗略目标（一句话概括）。
2. 列出初步范围（In Scope / Out of Scope）与预估改动文件列表。
3. 标记关键不确定性（`[NEEDS CLARIFICATION: ...]`）。
4. 评估影响面：改动文件数、是否跨服务、是否涉及数据结构变更、风险等级。
5. 按 `protocol/SDD_PROTOCOL.md` 三档规则判断推荐路径：
   - **简易流（`sketch-implement`）**（改动文件 ≤ 3 个 / 单点配置 / 纯原型 / 无跨服务与库表变更）：`wuxi-sdd-sketch → wuxi-sdd-implement → [merge] → [按需 wuxi-sdd-wiki:sync]`（直接以 `sketch.md` 进实现，不强写 `plan.md`/`tasks.md`）
   - **标准流（`standard`）**（有设计需要 / 多模块 / 1–3 天）：`wuxi-sdd-specify → wuxi-sdd-plan → wuxi-sdd-tasks → wuxi-sdd-implement → wuxi-sdd-review → wuxi-sdd-verify → [merge] → wuxi-sdd-wiki:sync`
   - **扩展流（`extended`）**（跨服务 / 数据结构变更 / 高风险）：标准流 + `data-model.md`/`contracts/` + `wuxi-sdd-analyze` + 强制 `wuxi-sdd-review` & `wuxi-sdd-verify`
6. **落盘前建工作区与固化外部输入**：
   - 无论哪一档，写 `sketch.md` 前先建好独立 worktree：CLI 模式执行 `"$SDD_RESOLVE" worktree create {feature-slug}`；Antigravity / Orca / Codex 等宿主托管工作区（含 Antigravity 参与的多 Agent 协同优先由 Antigravity 建区）在宿主建好 worktree 后运行 `"$SDD_RESOLVE" worktree adopt {feature-slug} [--name "<显示名>"]`。在该 worktree 内写 `meta.yaml`（`phase: sketch`、`status: draft | awaiting_approval | completed`，以及 `lane` 与四元组 `base_branch` / `feature_branch` / `worktree_name` / `worktree`）与 `sketch.md`。简易流不得因为「改动小」跳过 worktree（协议 `protocol/WORKSPACE_ISOLATION.md`）。
   - 若本次附带在线文档或外部资料（仅服务于本期需求；跨需求长期规范引导走 `wuxi-sdd-wiki ingest` 入 `docs/raw/`），在当前 worktree 内一次性固化到 `workitems/{YYYYMMDD}-{feature-slug}/inputs/`（含 `SOURCES.md` 登记 `SRC-xxx` + 静态 Markdown 快照/提取摘要/关键截图；大二进制与敏感原件遵循脱敏与不入 git 规则），供后续阶段只读复用。
7. 停止条件：用户完全没有描述目标时停止，要求用户说明想解决什么问题。

## 质量门禁

- Out of Scope 必须明确写出至少一条。
- 推荐路径必须有明确理由，不能无依据推荐；若推荐简易流，必须写出预估改动文件清单（≤ 3 个业务文件）与验证方式。
- 不在本阶段做技术选型或架构设计，不写代码。

## 输出文件

`workitems/{YYYYMMDD}-{feature-slug}/sketch.md` 与 `meta.yaml`，`sketch.md` 结构如下：

```md
# Sketch: {feature-slug}

## 一句话目标

## 当前上下文

- **Wiki Check**: `queried`（已阅 `docs/wiki/INDEX.md`、`lessons.md` 及关联页：...）/ `skipped`（未初始化 `docs/wiki/`）
- **外部输入**: `workitems/{YYYYMMDD}-{feature-slug}/inputs/SOURCES.md`（无外部资料则填 N/A）
- **背景摘要**:

## 初步范围

### In Scope

### Out of Scope

## 关键不确定性

- [NEEDS CLARIFICATION: ...]

## 影响面初判

- 预估改动文件数及清单：
- 是否跨服务：
- 是否涉及数据结构变更：
- 验收方式（简易流必填）：AC-001 [可观察的结果]，TEST-001 [如何验证 AC-001]

## 推荐路径

- 结论：简易流 / 标准流 / 扩展流
- 理由：
- 下一步：wuxi-sdd-implement / wuxi-sdd-specify

## 工作区

- Worktree：`.worktrees/{feature-slug}`（或 `@home/...` 托管路径，名称：`{worktree_name}`）　分支：`feat/{feature-slug}`　基线：`{base_branch}`
```

## 通用约束

- 不要跳过当前阶段直接写代码，除非用户明确要求。
- 对不确定信息使用 `[NEEDS CLARIFICATION: ...]` 标记，不要假设。
- 正式创建工作项时，草图必须写入 `workitems/{YYYYMMDD}-{feature-slug}/sketch.md`，路径相对仓库根，禁止本机绝对路径。
- 判断结论必须有明确理由，可被后续阶段引用。
- 产物服务于路径判断和后续阶段输入，避免空泛描述。
