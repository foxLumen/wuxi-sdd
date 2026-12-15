# Wuxi SDD · 吾析

[English](README.md) · **简体中文**

Wuxi SDD 让编程助手在独立的 Git 工作区里开发。合并前，可以从每条验收条件查到对应的测试、执行记录和审查意见。

## 一次核销，为什么多了两条记录？

两名店员同时扫同一个预约码，一人看到“成功”，另一人看到“已使用”。只看这两条提示，很容易漏掉数据库里的重复写入。

[核销示例](examples/reservation.zh-CN.md)里，验收条件 `AC-001` 要求只新增一条记录。同一个并发测试 `TEST-002` 跑了两次。

- 首次执行 `EVID-001` 失败，数据库新增了两条记录。
- 修复后 `EVID-003` 通过，只新增一条。验证报告引用这次结果，日志保留第一次失败。

## 安装到当前项目

> 帮我从 <https://github.com/foxLumen/wuxi-sdd> 安装 Wuxi SDD。先运行 `sdd.sh init --dry-run`，确认不会覆盖本地改动再执行 `sdd.sh init`。先别提交。

也可以在目标 Git 项目根目录运行。已有同级目录 `wuxi-sdd` 时，只运行第二行。

```sh
git clone --depth 1 https://github.com/foxLumen/wuxi-sdd.git ../wuxi-sdd &&
bash ../wuxi-sdd/sdd.sh init
```

`init` 安装 15 个技能和 `.sdd/` 项目文件。若提示基线分支（默认 `master`）缺文件，当前项目仍可试用。新工作区只会签出已提交的文件，详见[安装指南](guide.zh-CN.md)。

重开项目后，在支持 `.agents/skills/` 的助手里试试这个问题。

> 用 wuxi-sdd-sketch 分析两名店员同时扫同一个预约码的情况。列出风险和验收条件，不建分支、不改文件。

[技能索引](skills/INDEX.md) · [安装与选型](guide.zh-CN.md) · [隐私](PRIVACY.md) · [安全](SECURITY.md) · [贡献](CONTRIBUTING.md) · [MIT 许可](LICENSE) · [Spec Kit 模板声明](THIRD_PARTY_NOTICES.md)
