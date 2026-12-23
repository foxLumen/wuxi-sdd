# SDD Agent Routing（会话分工与模型路由协议）

本文件是 `SDD_PROTOCOL.md` 的配套约束，平台中立。用最简规则定义 **主对话 / 子对话分工**、**`agent` 与 `model` 配置方式**、以及 **不可妥协的职责隔离**，解耦具体 IDE（Cursor / Claude Code / Codex / Antigravity）与具体模型名。

---

## 三条核心原则

### 1. 主对话是唯一的人机拍板口

- **任意阶段的重活都可以派子对话执行**（包括大型规格/方案起草、代码调研、编码、审查、浏览器点验、文档归并），从而保持主对话上下文干净，并让各阶段都能自由切模型。
- **子对话不得替用户做业务拍板**：遇到模糊需求、架构取舍或越界冲突，子对话必须带着选项与依据回报主对话，由**主对话**向用户展示摘要与 `[NEEDS CLARIFICATION]` 歧义点，经用户确认后再推进。
- 高频多轮头脑风暴（如一句话需求刚起步）可直接留在主对话聊，省去来回转手延迟。

### 2. 两条不可妥协的职责隔离

1. **写与审隔离（`wuxi-sdd-review`）**：代码实现者不得充当自己唯一的 Reviewer；审查必须由**新开干净上下文、只读权限**的子对话对照实际规格或草图、适用方案、项目宪章与完整变更执行（优先选用与编码不同的强推理模型做交叉盲审），重点核查需求覆盖、范围越界、并发/安全边界以及**单测是否过度 mock 或弱断言**。
2. **验与改隔离（浏览器 L3 点验）**：浏览器子对话只负责操作页面、检查 Console/Network 报错并保存截图到 `evidence/`，**严禁顺手修改业务代码**。发现问题回报主对话分类（范围外只登记；范围内再派编码子对话最小 diff 修复，然后复测）。

### 3. 扁平路由：只配 `agent` 和 `model`

消费仓库可在 `.sdd/agent-routing.yaml` 中按「工作环节」或「具体 Skill 名」直接指定 `agent` 和/或 `model`（模板见 `wuxi-sdd-shared/templates/agent-routing.yaml.example`）。**不引入额外的中间层级**，未配置的环节按平台默认灵活决定。

#### `agent` 与 `model` 的区别

- **`model`**：管「**用哪个大脑**」（智商、速度、成本，如强推理模型、快速模型、异构模型）。
- **`agent`**：管「**派给哪个带专用工具/权限/专属提示词的执行者**」（例如带网页操作工具的 `browser`、工具层只读的 `research`/`Explore`、或项目自定义的 `.cursor/agents/codegen.md`）；填 **`main`** 表示强制留在当前主对话执行，不另开子对话。

| 你的需求 | 怎么配 | 生效规则 |
|---|---|---|
| 派给现成的专用执行者（浏览器 / 只读探索 / 自定义编码 agent） | 只填 `agent` | 调起对应子智能体（沿用其自带工具与提示词） |
| 不需要专用人设，只想让该阶段换个模型 | 只填 `model` | 派通用子对话并指定该 `model` |
| 用专用执行者，同时指定模型 | 两者都填 | 派该 `agent` 并传 `model`（若该 `agent` 自身已锁定模型则不覆盖） |
| 留在当前主对话，不派子对话 | `agent: main` | 当前主会话直接执行；若同时写了 `model`，因主对话无法自动切模型，仅作推荐提醒 |

---

## 环节参考与平台默认映射

| 环节键 | 覆盖场景 | 协议硬约束 | 常见平台 `agent` 示例 |
|---|---|---|---|
| `analysis` | 需求草图、规格、澄清、方案、拆任务、变更控制 | 禁止写业务代码；不确定点须回主对话请用户拍板 | 不配（主对话或通用子对话） |
| `research` | 存量代码调研（`research.md`）、影响面摸底 | **只读代码**，仅返回浓缩调用链与文件清单 | Antigravity: `research`；Claude Code: `Explore`；Cursor: 只读 `Task` |
| `coding` | `wuxi-sdd-implement` 与 `wuxi-sdd-loop` 修复段（TDD + 写代码） | 限定目标 worktree 与 File Map；共享 worktree 并行时禁止子对话改 `tasks.md` 与执行 `git` 写操作 | 自定义 `codegen`（如 `.cursor/agents/codegen.md`）或通用子对话 |
| `review` | `wuxi-sdd-review`、`wuxi-sdd-analyze`、`wuxi-sdd-release-review` | **新鲜上下文 + 只读**；不继承编码对话试错偏见 | 新开只读子对话（推荐配异构 `model`） |
| `browser` | `wuxi-sdd-verify`、`wuxi-sdd-loop` L3 浏览器点验 | **只取证不改业务代码**；截图/日志落 `evidence/` | Antigravity: `browser`；Cursor / Claude Code: Browser 或 Playwright MCP |
| `docs` | `wuxi-sdd-wiki`（初始化、项目原料摄取 `ingest`、前置检索 `query`、统一收口 `sync` 含对账补录/知识归并/经验台账、巡检 `lint`） | 只写已验证事实，缺依据标 `[待确认]` | 通用子对话或 `agent: main` |

> 需要给**单个具体 Skill**（如 `wuxi-sdd-plan`、`wuxi-sdd-review`）单独指定模型或执行者时，直接在 `.sdd/agent-routing.yaml` 顶层写 `wuxi-sdd-<name>: { agent: ..., model: ... }` 即可覆盖对应环节。

---

## 审查策略与降级规则

- **审查触发策略**：按 `SDD_PROTOCOL.md`「审查策略与兼容优先级」合并 `policies.review_policy` 与旧键 `require_independent_review: true`，各阶段使用同一结果。
- **失败升级**：编码子对话对同一任务/同一失败项连续失败 **≥ 2 轮**（或 `wuxi-sdd-loop` 触发 **三振 ≥ 3 轮**）时，必须停止同档位盲目重试，将失败日志、已尝试方案与 diff 摘要回报主对话，由主对话（或升级到强推理模型）重新定因或请用户介入。
- **单测审计**：编码子对话随实现写单测（TDD），但审查时必须核对测试是否真实覆盖目标 AC，有无过度 mock、恒真断言或跳过既有测试。
- **无子对话能力降级**：当平台不支持子对话（如纯网页对话）时，由当前会话串行切换视角执行；审查前必须显式重读完整变更与 `spec.md` 或 `sketch.md`，并在 `review.md` 标注 `mode: self-review (degraded)`，不得因降级放宽质量门禁。命中强制独立审查时，降级自审不能直接放行合并，须由独立新会话或独立人工评审补齐。
