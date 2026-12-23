# SDD Workspace Isolation（跨 Agent 工作区隔离与拆分合并协议）

本文件是 `SDD_PROTOCOL.md` 的配套约束，平台中立。所有 SDD skill 在进入规划、实现、验证或合并阶段前必须遵守。

> 在目标工作区根目录使用 `export SDD_RESOLVE=.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh`。全局安装改用 `export SDD_RESOLVE="$HOME/.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh"`，独立安装用 `export SDD_RESOLVE=.sdd/scripts/sdd-resolve.sh`。其他安装使用当前加载的共享技能入口。用 `"$SDD_RESOLVE" path <资源名>` 定位协议和模板，按文件优先使用项目覆写。

## 核心规则

**一个 workitem = 一个 feature 分支 + 一个独立 git worktree。**

`workitems/{YYYYMMDD}-{feature-slug}/` 只是**文档目录**，不构成隔离。真正的隔离单位是 git worktree：
每个 feature 的代码改动、SDD 产物、最终构建与未提交 WIP 都只存在于自己的 worktree 目录内。性能对照可按 `PERFORMANCE.md` 使用独立构建的基线，验收和证据归档仍在本工作区完成。

```text
<repo>/                              主检出：只用于切基线 / 合并 / 建 worktree，不直接实现
├── .worktrees/                      CLI 默认工作区根（.gitignore；亦可用 @sibling/... 或宿主托管目录）
│   ├── <slug-a>/   ← feat/<slug-a>  workitem A 的全部改动在这里
│   └── <slug-b>/   ← feat/<slug-b>  workitem B 的全部改动在这里
└── workitems/                       文档随各自分支提交，合并后才在主检出可见
```

## 跨 Agent 工作区兼容与四元组解耦

实际工程中同一 Git 仓库可能由 **Antigravity、Orca、Codex、Pi、DeepSeek、Cursor、Claude Code** 等多个 Agent 共同协作，且 **UI 工作区显示名（`worktree_name`）、磁盘目录路径（`worktree`）、Git 分支名（`feature_branch`）与 SDD 特性 ID（`feature_id`）四者可能各不相同**。

### 1. 多 Agent 建区优先级与互通矩阵

| 参与方组合 | 推荐建区方式 | 跨 Agent 互通表现 |
|---|---|---|
| **含 Antigravity 参与**（如 Antigravity + Orca / Codex / Pi / DeepSeek 协同） | **优先由 Antigravity 创建工作区** → 进入后执行 `adopt <slug> [--name "<显示名>"]` | Antigravity 不支持自定义根路径且无法读取外部自建目录；由其先建区后，**Orca / Codex / Pi / DeepSeek 均可在同一项目下通过 `git worktree list` 自动读取、展示并共享该 worktree**，避免重复建 `.worktrees/<slug>` 抢占分支 |
| **纯非 Antigravity 组合**（Orca / Codex / Pi / DeepSeek / Claude / Cursor） | 任一宿主原生创建 worktree 后执行 `adopt <slug>`；或运行 `create <slug> [--dir <自定义路径>]` | 所有 Agent 通过 Git worktree 注册表与厂商中立路径编码 100% 互通可见 |

### 2. 厂商中立双向路径编码（零本机用户名泄漏）

`meta.yaml` 中的 `worktree` 字段必须记录可双向还原的脱敏路径（严禁写本机绝对路径与个人用户名）：

| 物理目录位置 | `meta.yaml.worktree` 编码值 | `sdd-worktree.sh` 还原规则 | 典型覆盖工具 |
|---|---|---|---|
| 主仓库内部子目录 | 相对主检出根路径（如 `.worktrees/phase0-site`、`.claude/worktrees/phase0-site`） | `$MAIN_ROOT/<val>` | SDD CLI、Claude Code |
| 主仓库同级并列目录 | `@sibling/<相对父目录路径>`（如 `@sibling/myrepo-phase0`） | `$(dirname "$MAIN_ROOT")/<rel>` | Orca、Pi、CLI 并列工作树 |
| `$HOME` 下任意托管目录 | `@home/<相对 HOME 路径>`（如 `@home/.gemini/antigravity/worktrees/<repo>/<dir>`、`@home/.codex/worktrees/<id>/<repo>`） | `$HOME/<rel>` | Antigravity、Codex、Orca、Pi、DeepSeek、Cursor 及任意新 Agent |
| 非 `$HOME` 外部目录 | `@external/<目录基名>` | 通过 `git worktree list --porcelain` 匹配尾段目录名 | 容器 Worker、临时挂载盘 |

同时用 `worktree_name` 字段记录 IDE/宿主界面的工作区显示名称（当重命名 UI 环境而磁盘目录不变时，四元组依然一一清晰可溯）。

## 强制门禁

| 阶段（`phase`） | 门禁 | 失败处理 |
|---|---|---|
| `sketch` / `specify` 落盘前 | 独立 worktree 已就位（`create` 或宿主建区后 `adopt`）；`meta.yaml` 写齐 `base_branch` / `feature_branch` / `worktree_name` / `worktree` | 先建区或 `adopt`，再写产物 |
| `implement` 进入前 | `"$SDD_RESOLVE" worktree check [<slug>]` 退出码 0；前置规划阶段达 `status: completed` 且获用户批准 | 停止实现，报告并等待切回绑定 worktree 或完成规划门禁 |
| `review` / `verify` | review 与 verify 在同一 worktree 内执行；`verify.md` 记录脱敏 worktree 路径与分支 | 不得在主检出补做验证 |
| `closeout` / 合回清理 | `merge <slug>` 合回 `base_branch`（外部宿主目录默认保留，由宿主归档或显式 `--remove-external` 清理）；远程 PR 用 `remove <slug> --delete-branch --merged` | 已登记且按策略保留的目录正常验收。未登记目录只提示核对，禁止据此删除 |

`check` 的判定：

1. 当前目录不是主检出（`git worktree list` 首条）。
2. 当前分支不在受保护/基线分支列表，且非 detached HEAD。
3. 当前分支 == `meta.yaml.feature_branch`。
4. **同机严格校验 + 异机容错**：将 `meta.yaml.worktree` 还原为本机路径；若该路径在本机存在，则当前 `pwd -P` 必须与其 1:1 一致（否则 `FAIL`）；若原路径在本机不存在（异机拉取/云容器/重建工作区），只要当前处于非主检出且分支匹配，输出 `WARN`（提示可 `adopt` 更新路径）并放行。

## 并行开发：同 worktree 轻量并行 vs 多子 worktree 树形并行

- **多 feature 并行**：强制每个 feature 独立 worktree，**禁止**两个 feature 共享检出目录。
- **单 feature 内多子智能体并行**：
  - **方式 A（单 worktree 轻量并行）**：仅当各 Phase 文件集合严格无交集且互不踩踏构建/测试锁时允许；**子智能体严禁修改 `tasks.md`/`meta.yaml`、严禁执行任何 `git` 写操作**，状态更新与提交由主对话统一收口。
  - **方式 B（多子 worktree 树形并行，推荐用于重型多 Story）**：从 `feat/<slug>` 切出子 worktree（`create <slug>-p3 --base feat/<slug>` 或宿主建子 worktree 后 `adopt`），各自独立构建、TDD 与提交，完成后逐个 `merge` 回 `feat/<slug>`。

## 切开、拆分、变基与合回（提交树治理）

### 1. 切开点 = 合回点 = `meta.yaml.base_branch`

`create` 和 `adopt` 默认使用 `master`。项目可在 `.sdd/worktree.conf` 中设置 `SDD_BASE_BRANCH`。只有显式设为空字符串时才跟随主检出当前分支，主检出为 detached HEAD 时回退到 `master`。单个工作项可用 `--base <分支>` 覆盖项目设置，例如从尚未合入的功能分支切出子任务。

### 2. 合回策略（避免 `merged_commit` 死锁与外部宿主句柄损坏）

工作项合回前先按 `SDD_PROTOCOL.md`「合并前提」核对验收、必要的独立审查与授权。`worktree check` 与 `merge` 仅检查工作区和 Git 条件。若变基可能影响验证或审查，先单独变基并复核，再合回。

- **本地一键合回（推荐）**：
  ```bash
  "$SDD_RESOLVE" worktree merge <slug> [--rebase] [--strategy merge|ff|squash] [--remove-external]
  ```
  脚本通过 `resolve_worktree_path` 自动定位真实目录（不限 `.worktrees/`），合并前校验工作区干净、按策略合入 `base_branch`：
  - 若为 SDD 自建目录（`$WT_ROOT/<slug>`），合入后仅在无被忽略的本地文件时自动清理工作区与分支。无法确认时保留，核对并备份后再处理。
  - 若为外部宿主托管目录（Antigravity / Orca / Codex / Pi / DeepSeek 等）：默认**保留外部物理目录**，避免删崩活动会话 CWD 或孤立宿主状态句柄（在宿主 UI 归档，或切回主检出后加 `--remove-external` 清理）；
  - **不在合入后再往 feature 分支回填 `merged_commit`**（避免制造未合入新提交导致无法删分支的死锁）；`merged_into` 与 `phase: closeout, status: completed` 随主干收口提交落盘。
- **远程 PR 合入（含 Squash / Rebase Merge）**：
  同步本地基线并检查 `status`。若分支头已包含在基线中，可用下列命令清理。
  ```bash
  "$SDD_RESOLVE" worktree remove <slug> --delete-branch --merged [--remove-external]
  ```
  `--merged` 不跳过校验。远程 Squash / Rebase 改写提交时，从**已合入的 PR 记录**独立核对原分支头，另加 `--merged-head <原始完整提交号>`。脚本离线比对提交号，不能代查 PR。禁止用本地 HEAD 代填。无法核实或合入后有新提交时保留分支和工作区。
- **如何读 `status`**：`closeout` 和 `merged_into` 只表示历史记录。基线或绑定不明时显示「已记录合入，待核对」。确认当前分支头已合入且无本地文件时才显示「已合入，可清理」。发现合入后有新增提交时，保留工作区，先审查新增差异。即便使用 `--force`，删除分支仍要核实合入。

### 3. 叠分支级联变基（Stacked Branch）

当 `feat/b` 基于 `feat/a` 切出，而 `feat/a` 经过修改、rebase 或 squash 合入 `master` 后：

```bash
"$SDD_RESOLVE" worktree rebase <slug-b> --onto master
```

随后把 `feat/b` 的 `meta.yaml.base_branch` 更新为 `master`，并在 `feat/b` 内重跑验证。

### 4. 大工作区中途拆分（Split）

实施中发现单个 workitem 过大需拆为 A / B 两个独立工作区时（走 `wuxi-sdd-change-control`）：
1. 保留当前 worktree 作为 A，把剥离出的需求移入 A 的 `spec.md` Non-Goals 并标记关联 B；
2. 决定 B 是否依赖 A：独立从树根切，依赖 A 则基于 `feat/<slug-a>` 切（CLI 用 `create`，Antigravity 托管场景先在宿主建区再 `adopt`）；
3. 将对应未完成任务从 A 的 `tasks.md` 迁入 B，并在两边 `meta.yaml` 写明 `blocked_by` / `parallel_with`。

## 例外（必须显式登记，不得默认）

`isolation_override` **仅用于「跳过独立 worktree、破例在主检出直接改动」的场景**，且须填写具体原因：

- 纯 SDD 流程 / 规则 / 文档文件（`.sdd/`、`docs/`）的修订，不触碰业务代码；
- 紧急热修且用户明确要求跳过。

独立 worktree（包括 Antigravity / Orca / Codex 等外部托管 worktree）本身严格满足隔离原则，应通过 `worktree` 编码路径登记，**`isolation_override` 保持 `""`**（脚本对旧版遗留值 `antigravity-managed-worktree` 禁止放行主检出）。执行 `check` 时若临时需要主检出放行，可用 `SDD_ALLOW_MAIN=1`，仍要求当前分支不是受保护/基线分支。

## 隔离的边界（worktree 不解决的事）

- **端口 / Docker / 数据库** 是整机共享的。启动本地栈前先 `status` 查看占用；验证记录里写明「使用的是哪个 worktree 打包的产物」。
- `create --dir` 和 `SDD_WORKTREE_DIR` 只接受仓库内相对目录、`@sibling/<相对路径>` 或 `@home/<相对路径>`。禁止绝对路径、父目录跳转和软链接路径。
- **两端均忽略的本地普通文件**（如 `local/theme.json`，不得自动同步凭据、环境文件或软链接）在 `.sdd/worktree.conf` 的 `SDD_WORKTREE_SYNC` 声明，`create` / `adopt` 时自动同步。仓库内 `symlink` 模式生成**相对路径软链**；外部托管 worktree 或 Docker 容器挂载场景自动强制使用 `copy` 模式，避免相对软链层级错误。
- **依赖缓存 / 构建产物**（`node_modules/`、`target/`）各 worktree 独立，首次需重新安装/构建。

## 命令速查

```bash
"$SDD_RESOLVE" worktree create <slug> [--base <branch>] [--branch <name>] [--dir <root-dir>] [--name <workspace-name>]
"$SDD_RESOLVE" worktree adopt  <slug> [--name <workspace-name>] [--base <branch>] [--branch <name>]
"$SDD_RESOLVE" worktree check  [<slug>]
"$SDD_RESOLVE" worktree status
"$SDD_RESOLVE" worktree sync   [<slug>]
"$SDD_RESOLVE" worktree rebase <slug> [--onto <new-base>]
"$SDD_RESOLVE" worktree merge  <slug> [--strategy merge|ff|squash] [--rebase] [--keep-worktree] [--remove-external]
"$SDD_RESOLVE" worktree remove <slug> [--force] [--delete-branch [--merged [--merged-head <完整提交号>]]] [--remove-external]
"$SDD_RESOLVE" worktree prune
```

## 路径约定

- SDD 产物、skill、配置里的所有路径一律使用**相对仓库根路径**（`workitems/...`、`.sdd/...`、`.worktrees/...`、`docs/wiki/...`、`docs/raw/...`）或**厂商中立编码路径**（`@sibling/...`、`@home/...`、`@external/...`）。
- **禁止**出现本机绝对路径与个人用户名。
