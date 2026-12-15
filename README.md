# Wuxi SDD · 吾析

**English** · [简体中文](README.zh-CN.md)

Wuxi SDD gives your coding agent a separate Git worktree for each change. Before merging, you can trace an acceptance criterion to the test, the result and the review notes. The skills and templates are in Chinese.

## Can two scans create two check-ins?

Two staff members scan the same booking code at once. One sees “Checked in” and the other sees “Already used.” Both answers look right, even if the database recorded two visits.

In the [booking example](examples/reservation.md), `AC-001` requires exactly one new row. The same concurrency test, `TEST-002`, runs twice.

- The first run (`EVID-001`) fails. The database contains two new rows.
- After the fix, the rerun (`EVID-003`) passes with one new row. The report cites this result and the log keeps the original failure.

## Install in your project

> Install Wuxi SDD from <https://github.com/foxLumen/wuxi-sdd> in this project. Run `sdd.sh init --dry-run` first. If no local edits would be overwritten, run `sdd.sh init`. Leave the changes uncommitted.

Or run these commands from the target Git project root. If you already have a copy in `../wuxi-sdd`, use only the second line.

```sh
git clone --depth 1 https://github.com/foxLumen/wuxi-sdd.git ../wuxi-sdd &&
bash ../wuxi-sdd/sdd.sh init
```

`init` installs 15 skills and the `.sdd/` project files. A warning about missing files on the base branch (default `master`) still lets you try the skills here. A new worktree only gets committed files. See the [installation guide](guide.md).

Reopen the project in an agent that reads `.agents/skills/` and try this prompt.

> Use wuxi-sdd-sketch to list risks and acceptance criteria for two staff members scanning the same booking code at once. Leave files and branches untouched.

[Skill index](skills/INDEX.md) · [Setup and tool comparison](guide.md) · [Privacy](PRIVACY.md) · [Security](SECURITY.md) · [Contributing](CONTRIBUTING.md) · [MIT license](LICENSE) · [Spec Kit attribution](THIRD_PARTY_NOTICES.md)
