---
name: wuxi-sdd-shared
description: Wuxi SDD 共享协议、工作项模板、工程基线与工作区隔离脚本的统一资源入口。用 sdd-resolve.sh 在当前工作区逐文件解析项目覆写和同级共享资源。
license: MIT
metadata:
  version: "1.3.0"
  author: harry.ran
  role: 共享规范与脚本中心
---

# Wuxi SDD Shared（共享协议、模板、基线与脚本）

## 在目标工作区定位资源

从**当前加载的工作流技能目录**找到同级 `../wuxi-sdd-shared/scripts/sdd-resolve.sh`。命令始终在**目标 Git 工作区**运行。下表给出工作区根目录下的入口，按实际安装位置选一个设置 `SDD_RESOLVE`。进入另一个工作区或新终端时重新确认入口可用。

| 安装方式 | 当前 shell 中的设置 |
|---|---|
| 默认项目安装 | `export SDD_RESOLVE=.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh` |
| 默认全局安装 | `export SDD_RESOLVE="$HOME/.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh"` |
| `--standalone` 独立使用 | `export SDD_RESOLVE=.sdd/scripts/sdd-resolve.sh` |

使用客户端专属安装时将 `.agents` 换成对应的 `.cursor`、`.claude` 或 `.codex`。自定义安装使用实际加载的同级入口。临时绝对路径只传给进程，禁止写入项目。子智能体需要继承该变量或在自己的工作区重新设置。

```bash
"$SDD_RESOLVE" path protocol/SDD_PROTOCOL.md
"$SDD_RESOLVE" path templates/workitem/tasks.md
"$SDD_RESOLVE" worktree status
```

- `.sdd/constitution.md`、`.sdd/worktree.conf`、`.sdd/agent-routing.yaml` 属于项目配置。工作区脚本从主检出读取 `worktree.conf`。
- `path <资源名>` 只输出文件位置。按当前工作区的 `.sdd/<资源名>`、入口所属共享目录的 `<资源名>` 顺序查找，每个文件单独解析。禁止在技能目录执行工作区命令。
- `worktree <子命令>` 同样解析 `scripts/sdd-worktree.sh`，保留调用目录和退出码。0.10.x 和 0.11.0 旧脚本会被拦截。项目定制脚本与共享版本不同时，先检查来源与内容，仅对可信脚本单次使用 `SDD_TRUST_PROJECT_SCRIPT=1 "$SDD_RESOLVE" worktree status` 等命令。不要在项目配置或启动脚本中持久放行。
- 缺少入口、遇到软链接覆写或旧版文件时先运行安装器的 `--doctor`。新工作区若尚未包含安装文件，可单独安装或使用可信的全局入口。

## 资源清单

用 `path` 定位后按标题读取当前阶段和适用条款。入口先读 `SDD_PROTOCOL.md` 的 Routing & Risk Policy，按需查看阶段门禁、证据规则及专项协议。同一工作项的结论未失效时直接复用。

| 路径（相对本目录） | 用途 |
|---|---|
| `protocol/SDD_PROTOCOL.md` | 阶段状态机（`phase × status`）、设计/风险分流与完整 diff 复核、证据与产物规范（单一事实源） |
| `protocol/PERFORMANCE.md` | 性能优化专用实验与验收规则，复盘模板 `templates/workitem/performance.md`，可选复算模板 `templates/workitem/summarize.py.example` |
| `protocol/WORKSPACE_ISOLATION.md` | 独立 git worktree 隔离、跨 Agent 兼容（Antigravity / Orca / Codex / Cursor / Claude）与合回保护 |
| `protocol/AGENT_ROUTING.md` | 角色拆分、只读审查与浏览器取证子对话路由规范 |
| `templates/workitem/` | 工作项产物模板（`meta.yaml`、`spec.md`、`clarify.md`、`plan.md`、`data-model.md`、`tasks.md`、`review.md`、`verify.md`、`verify-log.md`、`release.md`、`subagent-prompt.md`） |
| `templates/workitem/reproduction.md` | 异常现场与复现记录，按需摘入已有问题节或用于多轮排查 |
| `templates/worktree.conf.example` | `.sdd/worktree.conf` 配置示例 |
| `templates/agent-routing.yaml.example` | `.sdd/agent-routing.yaml` 配置示例 |
| `baselines/karpathy-workflow.md` | 通用工程工作流基线（默认启用） |
| `baselines/spring-code-style.md` | Java/Spring 代码风格基线（按项目宪章按需启用） |
| `baselines/spring-javaformat.md` | spring-javaformat 格式化基线（按项目宪章按需启用） |
| `scripts/sdd-resolve.sh` | 解析资源文件，调用当前工作区的有效脚本 |
| `scripts/sdd-worktree.sh` | 工作区隔离脚本（自动定位消费仓库主检出并读取 `.sdd/worktree.conf`） |
| `LICENSE` / `THIRD_PARTY_NOTICES.md` | MIT 许可与第三方模板声明 |
