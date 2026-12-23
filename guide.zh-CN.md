# 项目安装与维护

[首页](README.zh-CN.md) · [English](guide.md)

准备一个有提交记录的 Git 项目。需要 Bash 3.2 以上和常用 Unix 工具，建议 Git 2.30 以上。已在 macOS 上验证项目安装。插件市场和不同客户端的自动发现需各自核实。

## 安装与检查

在编程助手里打开目标项目，发给它这句话。

> 从 <https://github.com/foxLumen/wuxi-sdd> 安装 Wuxi SDD 到当前项目。先运行 `sdd.sh init --dry-run`，确认不会覆盖本地改动再执行 `sdd.sh init`。先别提交。

也可以在项目根目录直接运行以下命令。同级目录已有可信的 `wuxi-sdd` 副本时，只运行第二行。

```sh
git clone --depth 1 https://github.com/foxLumen/wuxi-sdd.git ../wuxi-sdd &&
bash ../wuxi-sdd/sdd.sh init
```

安装前可用 `bash ../wuxi-sdd/sdd.sh init --dry-run` 查看逐项清单。安装范围包括 `.sdd/`、`.agents/skills/wuxi-sdd-*/` 和 `.gitignore` 中缺少的 `.worktrees/` 规则。安装器不会提交、创建分支或删除工作区。

`init` 会自动检查。以后可以单独执行只读检查。

```sh
bash ../wuxi-sdd/sdd.sh doctor
```

| doctor 退出码 | 含义 | 处理 |
| --- | --- | --- |
| 0 | 所需文件在本地和基线中一致 | 重开项目，试用 `wuxi-sdd-sketch` |
| 1 | 生效的资源过期、安装不完整，或分支、配置、忽略规则有误 | 对照提示检查。项目不用 `master` 时，在主检出的 `.sdd/worktree.conf` 设置 `SDD_BASE_BRANCH` 后重查 |
| 2 | 本地已装好，但新增、更新或删除尚未全部进入基线 | 检查差异，按团队约定将安装文件纳入基线，或在新工作区另装。此时 `init` 显示警告并返回 0 |

新工作区从基线提交签出。本地未提交的文件不会随它出现。检查仅覆盖项目文件和 Git 状态，助手能否加载技能仍取决于客户端。

## 项目知识如何维护

`sdd.sh init` 安装技能和模板。之后，编程助手按 [wuxi-sdd-wiki](skills/wuxi-sdd-wiki/SKILL.md) 的指引维护项目文档。把这些记录和代码一起纳入 Git，团队成员就能查到同一套规则和依据。

**第一份需求。** 用 `wuxi-sdd-specify` 写规格时，如果项目还没有 Wiki，助手会先创建分区导航 `docs/wiki/INDEX.md` 和 `docs/wiki/lessons.md`；随着首次同步确认项目边界和映射，渐进建立 `docs/wiki/overview.md`（项目定位、核心业务主链路与业务↔技术映射总表），再按需拆出 `docs/wiki/business/` 与 `docs/wiki/tech/`（技术页只写边界、横切机制与源码指针，不手抄代码或表字段明细）。长期适用的外部协议仍放在与 Wiki 物理隔离的 `docs/raw/`，避免全文检索被旧原文污染；单次需求的资料留在工作项里。

**代码合并或发布后。** 助手用 `sync` 在最新基线上幂等对照代码和测试结果，仅按内容驱动更新受影响的业务规则、技术不变式、总览映射或设计决策。返工和回滚记录另存到 `lessons.md`，注明原因和来源工作项。之前没用 SDD 的提交也可以事后补录。

**下一次开发。** 写规格、做方案或排查缺陷前，助手先查索引和相关经验，再读对应的主题页。比如准备给订单列表加“继续支付”，可以先让助手做一次只读查询。

> 用 wuxi-sdd-wiki 的 query 模式查一下，支付超时后为什么要查原单？上次的测试漏了什么？请给出来源，并列出从订单列表重试时要补的验收条件。先不改文件。

**单独整理知识。** 即使没有开发任务，也可以让助手用 `wuxi-sdd-wiki` 的 `init` 模式为已有文档就地建索引，对照代码整理领域术语、模块边界和设计依据。文档和代码有出入的地方标为待确认。

以[重复扣款案例](examples/payment.zh-CN.md)为例，下面这些问题可以直接在仓库里查到答案。

| 下次要查什么 | 去哪里找 |
| --- | --- |
| 当时怎么复现，哪次复测通过了 | `workitems/<id>/` 下的规格、审查意见和验证日志。单次需求的材料放在 `inputs/`，多轮排查现场和性能复盘按需放在 `evidence/` |
| 当前哪些订单只能扣一次，回执超时后查哪笔支付 | `docs/wiki/` 下的领域规则、接口约定和设计决策，注明来源 |
| 渠道协议里如何定义支付状态 | 用 `ingest` 把可跨需求复用的资料整理到 `docs/raw/`，记录版本和出处。敏感材料只保留脱敏摘要 |
| 哪种测试以前漏过问题 | `docs/wiki/lessons.md` 记录返工原因、影响范围和来源工作项 |

同类问题反复出现（默认跨工作项累计 3 次），或发生严重事故、上线回滚时，助手会提出改进建议。是否写入模块文档、项目规范或模板，由团队确认。可用 `lint` 查找断链、过期页面和待评估的经验。

## 已有全局技能

如果客户端已提供全部 16 个技能（含 `wuxi-sdd-shared`），只需初始化项目配置（`.sdd/worktree.conf` 和 `.sdd/agent-routing.yaml`）。仅当需要让未装全局技能的同事通过 `.sdd/` 直接获取只读协议和脚本时再追加 `--standalone`。不加 `--with-skills` 时，`--doctor` 先查 `SDD_RESOLVE` 指定的共享入口，再查项目和全局的 `.agents`、`.cursor`、`.claude`、`.codex`，最后查独立安装。它核对文件内容，不会启动客户端。

```sh
bash ../wuxi-sdd/scripts/install-to-project.sh .
bash ../wuxi-sdd/scripts/install-to-project.sh . --doctor
```

在目标工作区根目录运行工作区命令。项目安装时可直接使用下列示例。全局安装把入口改为 `"$HOME/.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh"`，独立安装用 `.sdd/scripts/sdd-resolve.sh`。其他客户端按[共享技能说明](skills/wuxi-sdd-shared/SKILL.md)设置。

```sh
export SDD_RESOLVE=.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh
"$SDD_RESOLVE" path templates/workitem/tasks.md
"$SDD_RESOLVE" worktree status
```

项目 `.sdd/` 下的同名文件逐项优先。先审阅项目脚本，再决定是否按提示单次放行定制版本。合入后若功能分支又有提交，请保留工作区。`--merged` 仍会验证分支头。远程 Squash / Rebase 需从已合入的 PR 独立核实原始完整提交号，详见[清理规则](skills/wuxi-sdd-shared/protocol/WORKSPACE_ISOLATION.md)。

## 更新、恢复和卸载

换用新版发行包，先预演，再运行原安装命令。保留现有的 `worktree.conf` 和 `agent-routing.yaml`。其他受管文件有差异时，更新前会备份到 Git 元数据目录并打印路径。安装后检查失败不会自动回滚，恢复前先比对备份。

从 0.10.x 升级后，如果 `doctor` 报告旧副本，先检查下面的预演清单。使用独立模式的项目沿用 `--standalone` 更新。

```sh
bash ../wuxi-sdd/scripts/install-to-project.sh . --prune-legacy --dry-run
```

核对后去掉 `--dry-run` 再执行。清理只处理已确认的旧版布局中路径和 SHA-256 均匹配的 0.10.x 文件，先备份再移除。项目定制、独立副本和来源不明的文件会保留。按提示核对差异，再运行 `bash ../wuxi-sdd/sdd.sh doctor`。旧文件的删除也要纳入基线，避免新工作区重新签出。

卸载时按预演清单或 Git 差异移除本次安装的副本，按需恢复原文件。保留项目宪章、工作项、Wiki、自定义配置和活动工作区。确认不用后再移除新增的忽略规则。

## 工作区和配图

- [工作区脚本](skills/wuxi-sdd-shared/protocol/WORKSPACE_ISOLATION.md)只解析配置模板中的六个字段。工作区可放在仓库内已忽略的相对目录、`@home/...` 或 `@sibling/...`。本地文件默认不同步，配置后只能同步两端都忽略的非敏感普通文件。合并、迁移或清理前先核对本地改动。
- 另装 [Wuxi Fig](https://github.com/foxLumen/wuxi-fig) 后，可在 `.sdd/agent-routing.yaml` 现有的 `diagrams` 段指定 `skill: wuxi-fig` 和 `trigger: always`。配置不会下载技能，缺失时回退到内联图。
- 再分发项目文件时保留 `wuxi-sdd-shared/LICENSE` 与 `wuxi-sdd-shared/THIRD_PARTY_NOTICES.md`（`--standalone` 模式对应保留 `.sdd/` 下同名文件）。单独分发技能时附上 [MIT 许可全文](LICENSE)。

## 什么时候用 Wuxi SDD

从第一版功能到后续迭代，团队都可以用 SDD 追溯一条规则为什么存在、哪些测试验证过它。只想梳理项目知识时，可以单独用 Wiki 技能。多个需求并行开发时，每个需求可以有自己的工作区。

| 主要需求 | 可以先看 |
| --- | --- |
| 从功能规格拆出方案和任务 | [Spec Kit](https://github.com/github/spec-kit) |
| 对照已有规格审阅变更，完成后归档 | [OpenSpec](https://github.com/Fission-AI/OpenSpec) |
| 让助手按测试驱动开发、按任务审查代码 | [Superpowers](https://github.com/obra/superpowers) |
| 按验收条件复查实现和测试，下次改动时复用领域规则与排错经验 | [Wuxi SDD 工作流程](skills/wuxi-sdd-shared/protocol/SDD_PROTOCOL.md) |

目标明确、无需新设计取舍的改动可从 `wuxi-sdd-sketch` 开始，不限文件数。需要定义规则、比较方案或协调模块依赖时用 `wuxi-sdd-specify`。排查或修复可用 `wuxi-sdd-loop`。低风险简易流首次通过且无强制审查或正式验收要求时，同提 `sketch.md` 与 `meta.yaml`，Loop 复用有效证据。

新安装默认 `policies.review_policy: risk`。升级保留项目配置，`always` 或旧键 `require_independent_review: true` 均要求全量独立审查与正式验证。高风险和扩展流必须独立审查，降级自审须标明并由独立评审补齐。合并前由执行者核对验收、必要审查和授权。失败或待签字时保留工作区。
