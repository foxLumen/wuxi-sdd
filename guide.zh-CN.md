# 项目安装与维护

[首页](README.zh-CN.md) · [English](guide.md)

准备一个有提交记录的 Git 项目。需要 Bash 3.2 以上和常用 Unix 工具，建议 Git 2.30 以上。已在 macOS 上验证项目安装。插件市场和不同客户端的自动发现需各自核实。

## 安装与检查

在目标项目根目录运行。如果已下载可信发行包并解压到同级的 `wuxi-sdd` 目录，跳过第一行。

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
| 1 | 文件缺失或被改动，或分支、配置、忽略规则有误 | 对照提示检查。项目不用 `master` 时，在主检出的 `.sdd/worktree.conf` 设置 `SDD_BASE_BRANCH` 后重查 |
| 2 | 本地已装好，基线还缺少文件或版本不同 | 检查差异，按团队约定将安装文件纳入基线，或在新工作区另装。此时 `init` 显示警告并返回 0 |

新工作区从基线提交签出。本地未提交的文件不会随它出现。检查仅覆盖项目文件和 Git 状态，助手能否加载技能仍取决于客户端。

## 项目知识如何维护

`sdd.sh init` 安装技能和模板。整理知识由编程助手按 [wuxi-sdd-wiki](skills/wuxi-sdd-wiki/SKILL.md) 的指引完成。换一个会话或换一位开发者，只要能读到同一个仓库，就能查到这些记录。

**接手旧项目。** 可以先让助手从已有文档建立索引，保留原来的目录结构。下面的技能名和模式用在对话里。

> 用 wuxi-sdd-wiki 的 init 模式整理这个项目。先索引已有文档，再根据代码和协议说明订单状态、支付模块的边界和当初为什么这样设计。附上出处，找不到依据的地方标为待确认。

**开始下一次改动。** 写规格、做方案或排查缺陷前，助手会先读 `docs/wiki/INDEX.md` 和 `docs/wiki/lessons.md`，再查相关主题页。没有 Wiki 时，标准流程会先建一个最小索引。只想问问题，可以用 `query` 只读查询。文档与代码冲突时，先标出差异。

**合并或发布后。** 助手用 `sync` 核对实际改动，只更新有变化的内容。也可以对已有提交单独补录。以[重复支付](examples/payment.zh-CN.md)为例。

| 下次要查什么 | 去哪里找 |
| --- | --- |
| 当时怎么复现，哪次复测通过了 | `workitems/<id>/` 下的规格、审查意见和验证日志。单次需求的材料放在 `inputs/` |
| 当前哪些订单只能扣一次，回执超时后查哪笔支付 | `docs/wiki/` 下的领域规则、接口约定和设计决策，注明来源 |
| 渠道协议里如何定义支付状态 | 用 `ingest` 把可跨需求复用的资料整理到 `docs/raw/`，记录版本和出处。敏感材料只保留脱敏摘要 |
| 哪种测试以前漏过问题 | `docs/wiki/lessons.md` 记录返工原因、影响范围和来源工作项 |

同类问题反复出现（默认跨工作项累计 3 次），或发生严重事故、上线回滚时，助手会提出改进建议。是否写入模块文档、项目规范或模板，由团队确认。可用 `lint` 查找断链、过期页面和待评估的经验。

## 已有全局技能

如果客户端已提供全部 15 个技能，只需安装项目文件。用同一脚本的 `--doctor` 检查项目文件，脚本不会检查客户端的全局技能。

```sh
bash ../wuxi-sdd/scripts/install-to-project.sh .
bash ../wuxi-sdd/scripts/install-to-project.sh . --doctor
```

## 更新、恢复和卸载

换用新版发行包，先预演，再运行原安装命令。保留现有的 `worktree.conf` 和 `agent-routing.yaml`。其他受管文件有差异时，更新前会备份到 Git 元数据目录并打印路径。安装后检查失败不会自动回滚，恢复前先比对备份。

卸载时按预演清单或 Git 差异移除本次安装的副本，按需恢复原文件。保留项目宪章、工作项、Wiki、自定义配置和活动工作区。确认不用后再移除新增的忽略规则。

## 工作区和配图

- [工作区脚本](protocol/WORKSPACE_ISOLATION.md)只解析配置模板中的六个字段。工作区可放在仓库内已忽略的相对目录、`@home/...` 或 `@sibling/...`。本地文件默认不同步，配置后只能同步两端都忽略的非敏感普通文件。合并、迁移或清理前先核对本地改动。
- 另装 [Wuxi Fig](https://github.com/foxLumen/wuxi-fig) 后，可在 `.sdd/agent-routing.yaml` 现有的 `diagrams` 段指定 `skill: wuxi-fig` 和 `trigger: always`。配置不会下载技能，缺失时回退到内联图。
- 再分发项目文件时保留 `.sdd/LICENSE` 与 `.sdd/THIRD_PARTY_NOTICES.md`。单独分发技能时附上 [MIT 许可全文](LICENSE)。

## 什么时候用 Wuxi SDD

跨模块功能、多个助手并行开发、需要复查验收记录的改动，适合各用一个工作区。只改一句提示语，直接看差异通常更快。

| 主要需求 | 可以先看 |
| --- | --- |
| 从功能规格拆出方案和任务 | [Spec Kit](https://github.com/github/spec-kit) |
| 对照已有规格审阅变更，完成后归档 | [OpenSpec](https://github.com/Fission-AI/OpenSpec) |
| 让助手按测试驱动开发、按任务审查代码 | [Superpowers](https://github.com/obra/superpowers) |
| 按验收条件复查实现和测试，下次改动时复用领域规则与排错经验 | [Wuxi SDD 工作流程](protocol/SDD_PROTOCOL.md) |

小改动可以从 `wuxi-sdd-sketch` 开始。多模块需求用 `wuxi-sdd-specify` 写规格，修复已有问题可直接调用 `wuxi-sdd-loop`。独立审查需要新的只读会话，客户端不支持时须在报告中注明自审。
