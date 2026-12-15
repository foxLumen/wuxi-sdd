# Privacy · 数据处理

## English

The installer copies skills and project files, updates `.gitignore` and may back up changed files under the Git directory. The worktree helper reads Git state and local settings. Neither script sends usage analytics. Downloading the package contacts the host you choose. Git hooks, coding agents, model providers and optional tools have their own data handling.

- Remove credentials, personal details and signed URLs from inputs, logs and screenshots. Work items and wiki pages can enter Git history.
- Local file sync is off by default. If enabled, select only non-sensitive files ignored in both checkouts. Check external worktrees for separate copies and review local backups before cleanup.
- Set `diagrams.skill` to `none` to use inline Mermaid without a drawing skill. Check your agent and model provider settings before sharing confidential material.

[Report a concern](SECURITY.md)

## 简体中文

安装脚本会复制技能和项目文件、更新 `.gitignore`，并可能把改动前的文件备份到 Git 目录。工作区脚本读取 Git 状态和本地配置。两者都不发送使用统计。下载发行包会访问所选的托管平台。Git 钩子、编程助手、模型服务商和可选工具各自处理数据。

- 需求、日志和截图中的账号口令、个人信息和带签名的链接需要先脱敏。工作项和 Wiki 页面可能进入 Git 历史。
- 本地文件同步默认关闭。启用后只选两端都忽略的非敏感文件。清理前核对外部工作区的独立副本和本地备份。
- 将 `diagrams.skill` 设为 `none` 可使用内联 Mermaid，跳过外部绘图技能。提供敏感资料前，先核对助手和模型服务商的设置。

[报告问题](SECURITY.md)
