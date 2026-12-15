# Project installation and maintenance

[Home](README.md) · [简体中文](guide.zh-CN.md)

Start in a Git project with at least one commit. You need Bash 3.2 or later and standard Unix tools. Git 2.30 or later is recommended. We tested the installer on macOS. Marketplace installation and skill discovery depend on your client.

## Install and check

Open the target project in your coding agent and ask it to install the plugin.

> Install Wuxi SDD from <https://github.com/foxLumen/wuxi-sdd> in this project. Run `sdd.sh init --dry-run` first. If no local edits would be overwritten, run `sdd.sh init`. Leave the changes uncommitted.

Or run these commands from the project root. If you already have a trusted copy in a sibling directory called `wuxi-sdd`, run only the second line.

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

`sdd.sh init` installs skills and templates. Your coding agent follows [wuxi-sdd-wiki](skills/wuxi-sdd-wiki/SKILL.md) to maintain the project documentation. Keep these records alongside the code in Git so teammates can find the same rules and their sources.

**The first feature.** If there is no wiki yet, `wuxi-sdd-specify` creates `docs/wiki/INDEX.md` and `docs/wiki/lessons.md` when drafting the first spec. Use `ingest` to keep the source and version of a reusable provider contract and add confirmed rules to the relevant domain page. Keep references specific to one change with its work item.

**After a merge or release.** In `sync` mode the agent checks the code and tests, then updates only the affected business rules, API contracts and design decisions. It records the causes of rework or rollbacks in `lessons.md` with links to the work items. It can also document earlier commits made outside SDD.

**The next change.** Before drafting a spec, planning or investigating a bug, the agent checks the index and past lessons, then reads the relevant topics. For example, before adding a Pay button to order history, try a read-only query.

> Use wuxi-sdd-wiki in query mode. Why do we check the original payment after a timeout? What did the previous test miss? Cite the sources and suggest acceptance criteria for retrying from order history. Leave files untouched.

**Using the wiki on its own.** Even without a new feature, you can ask the agent to run `wuxi-sdd-wiki` in `init` mode to index existing docs in place. It checks domain terms, module boundaries and design decisions against the code and flags discrepancies for the team to resolve.

Here’s where to look in the [duplicate charge example](examples/payment.md).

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

From the first feature onward, your team can trace why a rule exists and which tests cover it. Use the wiki skill on its own to organize project knowledge. When developing features in parallel, give each one a separate worktree.

| If you need to… | Start with |
| --- | --- |
| Break a feature spec into a plan and tasks | [Spec Kit](https://github.com/github/spec-kit) |
| Review changes against existing specs and archive them | [OpenSpec](https://github.com/Fission-AI/OpenSpec) |
| Guide an agent through test-driven development and task reviews | [Superpowers](https://github.com/obra/superpowers) |
| Verify the implementation and tests against each requirement, then reuse business rules and debugging lessons | [Wuxi SDD workflow](protocol/SDD_PROTOCOL.md) |

Use `wuxi-sdd-sketch` for a small change, `wuxi-sdd-specify` for a feature spanning modules or `wuxi-sdd-loop` to investigate a bug. Independent review requires a fresh read-only session. If the client cannot start one, the report must disclose self-review.
