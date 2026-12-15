# Wuxi SDD · 吾析

[English](README.md) · **简体中文**

Wuxi SDD 是一套给编程助手用的**规格驱动开发技能**，适合长期维护 Git 项目的开发者和团队。

开发前，助手先查项目已有的业务规则和设计决策，再把需求拆成任务。合并前，你可以逐条核对验收条件、代码审查意见和测试结果。这次改动中值得复用的排查经验，也会留在项目 Wiki 里。

## 用户点了两次支付，会扣两次钱吗？

在这个回归测试里，支付渠道已扣款，商户却没收到回执。用户等到页面超时，又点了一次支付。订单状态看起来正常，模拟渠道却记了两笔成功扣款。

修复后，第二次点击只查询原支付单。测试日志里保留了第一次失败和复测通过的记录。合并后，助手分别更新两处文档。

- 项目 Wiki 的**支付规则**写明，这类订单一次付清，最多只能有一笔成功扣款。
- `docs/wiki/lessons.md` 记下**测试漏掉的检查**。模拟回执丢失时，还得按订单核对渠道的成功扣款笔数。

下次给订单列表加“继续支付”按钮，换个助手也能查到这些记录，提前想到一个跨页面的测试用例。第一次在收银台付款，第二次从订单列表进入，两个入口能找到同一笔支付吗？

[修复后的时序图](images/payment.zh-CN.svg) · [从失败记录到下一次验收](examples/payment.zh-CN.md)

## 安装到当前项目

> 帮我从 <https://github.com/foxLumen/wuxi-sdd> 安装 Wuxi SDD。先运行 `sdd.sh init --dry-run`，确认不会覆盖本地改动再执行 `sdd.sh init`。先别提交。

也可以在目标 Git 项目根目录运行。已有同级目录 `wuxi-sdd` 时，只运行第二行。

```sh
git clone --depth 1 https://github.com/foxLumen/wuxi-sdd.git ../wuxi-sdd &&
bash ../wuxi-sdd/sdd.sh init
```

`init` 安装 15 个技能和 `.sdd/` 项目文件。若提示基线分支（默认 `master`）缺文件，当前项目仍可试用。新工作区只会签出已提交的文件，详见[安装指南](guide.zh-CN.md)。

## 第一次用

在支持 `.agents/skills/` 的助手里重开项目。接手旧代码时，可以先只读地了解现状。

> 用 wuxi-sdd-sketch 看看这个项目是怎么处理支付超时的。先查已有的项目 Wiki 和返工记录，再核对代码。列出依据、待确认的问题和建议补的测试。先不建分支，不改文件。

- 开发跨模块功能时，用 `wuxi-sdd-specify` 写清范围和验收条件。多个需求可以在独立的 Git 工作区并行开发。
- 修复缺陷时，用 `wuxi-sdd-loop` 复现问题、修改代码并复测。
- 跟进上线时，用 `wuxi-sdd-release-review` 检查回滚方案，记录部署后的冒烟测试和观察结果。
- 接手老项目时，可以单独用 [wuxi-sdd-wiki](skills/wuxi-sdd-wiki/SKILL.md) 整理领域术语、接口约定和历史决策。[项目知识如何维护](guide.zh-CN.md#项目知识如何维护)

[技能索引](skills/INDEX.md) · [安装与选型](guide.zh-CN.md) · [隐私](PRIVACY.md) · [安全](SECURITY.md) · [贡献](CONTRIBUTING.md) · [MIT 许可](LICENSE) · [Spec Kit 模板声明](THIRD_PARTY_NOTICES.md)
