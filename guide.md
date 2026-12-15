# Project installation and maintenance

[Home](README.md) · [简体中文](guide.zh-CN.md)

Start in a Git project with at least one commit. You need Bash 3.2 or later and standard Unix tools. Git 2.30 or later is recommended. We tested the installer on macOS. Marketplace installation and skill discovery depend on your client.

## Install and check

Run these commands from the target project root. Skip the first line if you already have a trusted copy in a sibling directory called `wuxi-sdd`.

```sh
git clone --depth 1 https://github.com/foxLumen/wuxi-sdd.git ../wuxi-sdd &&
bash ../wuxi-sdd/sdd.sh init
```

To preview the file list, use `bash ../wuxi-sdd/sdd.sh init --dry-run`. The installer writes `.sdd/`, `.agents/skills/wuxi-sdd-*/` and a missing `.worktrees/` rule in `.gitignore`. It never commits changes, creates branches or removes worktrees.

`init` runs a check automatically. To repeat just the read-only check, run:

```sh
bash ../wuxi-sdd/sdd.sh doctor
```

| doctor exit code | Meaning | Next step |
| --- | --- | --- |
| 0 | The project files match the base branch | Reopen the project and try `wuxi-sdd-sketch` |
| 1 | A file is missing or changed, or a branch, setting or ignore rule needs attention | Check the reported path. If you use a branch other than `master`, set `SDD_BASE_BRANCH` in the primary checkout’s `.sdd/worktree.conf` and check again |
| 2 | The installation works here but the base branch lacks some files or has another version | Review the changes and include the files in the base branch if appropriate, or install in the new worktree. In this case `init` warns and exits 0 |

A new worktree starts from the base commit. Uncommitted installation files stay in your original checkout. The check inspects files and Git state. Only your client can confirm that it loaded the skills.

## How the project wiki works

`sdd.sh init` installs skills and templates. Your coding agent follows [wuxi-sdd-wiki](skills/wuxi-sdd-wiki/SKILL.md) to maintain the documents. Another developer or a new session can read them from the same repository.

**Joining an existing project.** Ask your agent to index the current documentation in place. The skill names and modes below are for use in conversation.

> Use wuxi-sdd-wiki in init mode to index the existing docs. Check the code and contracts for order states, the boundaries of the payment module and the reasons behind those decisions. Cite sources and flag anything you can’t verify.

**Starting a change.** Before writing a spec, planning or investigating a bug, the agent reads `docs/wiki/INDEX.md` and `docs/wiki/lessons.md`, then opens the relevant topics. The standard workflow creates a minimal index if none exists. Use `query` for a read-only lookup. The agent flags discrepancies between docs and code.

**After a merge or release.** In `sync` mode the agent checks what changed and updates only the affected pages. You can also ask it to document an earlier commit. Here’s where to look in the [duplicate payment example](examples/payment.md).

| Question | Where to look |
| --- | --- |
| How did we reproduce it? Which rerun passed? | Specs, reviews and test logs in `workitems/<id>/`. The `inputs/` subdirectory holds material specific to that change. |
| Which orders allow one charge? Which payment do we query after a timeout? | Domain rules, API contracts and design decisions in `docs/wiki/`, with sources. |
| How does the provider define a payment status? | Use `ingest` to keep reusable references in `docs/raw/` with versions and sources. Keep only redacted summaries of sensitive material. |
| What did an earlier test miss? | `docs/wiki/lessons.md` records the cause of rework, its scope and the work items involved. |

When a pattern recurs (by default, three occurrences across work items) or a serious incident or rollback occurs, the agent proposes a change. The team decides whether to update module documentation, project rules or templates. Use `lint` to find broken links, stale pages and lessons awaiting review.

## Already have the skills globally?

If your client provides all 15 skills, install just the project files. This check skips global skill discovery.

```sh
bash ../wuxi-sdd/scripts/install-to-project.sh .
bash ../wuxi-sdd/scripts/install-to-project.sh . --doctor
```

## Update, restore or uninstall

Preview the new package, then repeat the original installation command. The installer keeps your existing `worktree.conf` and `agent-routing.yaml`. It backs up changed managed files under the Git directory and prints the location. If a check fails after installation, compare backups before restoring files. There is no automatic rollback.

To uninstall, use your preview or Git history to identify installed copies. Restore previous files as needed. Keep the project constitution, work items, wiki, local configuration and active worktrees. Remove the added ignore rule only when you no longer need it.

## Worktrees and diagrams

- The [worktree helper](protocol/WORKSPACE_ISOLATION.md) reads six plain-text settings. Use an ignored relative directory, `@home/...` or `@sibling/...`. Local sync is off by default and accepts only non-sensitive regular files ignored at both ends. Review local changes before moving, merging or cleaning up a worktree.
- To use [Wuxi Fig](https://github.com/foxLumen/wuxi-fig), install it separately. Set `skill: wuxi-fig` and `trigger: always` in the existing `diagrams` section of `.sdd/agent-routing.yaml`. Routing never downloads skills and falls back to inline diagrams if the skill is unavailable.
- Redistribute project files with `.sdd/LICENSE` and `.sdd/THIRD_PARTY_NOTICES.md`. Include the [MIT license](LICENSE) with any standalone skill.

## When to use Wuxi SDD

Separate worktrees pay off when a feature spans modules, agents work in parallel or you need to revisit a test result later. For a one-line copy edit, reviewing the diff is usually quicker.

| If you need to… | Start with |
| --- | --- |
| Break a feature spec into a plan and tasks | [Spec Kit](https://github.com/github/spec-kit) |
| Review changes against existing specs and archive them | [OpenSpec](https://github.com/Fission-AI/OpenSpec) |
| Guide an agent through test-driven development and task reviews | [Superpowers](https://github.com/obra/superpowers) |
| Verify the implementation and tests against each requirement, then reuse business rules and debugging lessons | [Wuxi SDD workflow](protocol/SDD_PROTOCOL.md) |

Use `wuxi-sdd-sketch` for a small change, `wuxi-sdd-specify` for a feature spanning modules or `wuxi-sdd-loop` to investigate a bug. Independent review requires a fresh read-only session. If the client cannot start one, the report must disclose self-review.
