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
| 1 | An active resource is outdated, a file is missing or changed, or project settings need attention | Check the reported path. If you use a branch other than `master`, set `SDD_BASE_BRANCH` in the primary checkout’s `.sdd/worktree.conf` and check again |
| 2 | The installation works here but the base branch is missing additions, updates or deletions | Review the changes and include the files in the base branch if appropriate, or install in the new worktree. In this case `init` warns and exits 0 |

A new worktree starts from the base commit. Uncommitted installation files stay in your original checkout. The check inspects files and Git state. Only your client can confirm that it loaded the skills.

## How the project wiki works

`sdd.sh init` installs skills and templates. Your coding agent follows [wuxi-sdd-wiki](skills/wuxi-sdd-wiki/SKILL.md) to maintain the project documentation. Keep these records alongside the code in Git so teammates can find the same rules and their sources.

**The first feature.** If there is no wiki yet, `wuxi-sdd-specify` creates a partitioned `docs/wiki/INDEX.md` and `docs/wiki/lessons.md`; once the first sync confirms system scope and a business-to-tech mapping, it progressively creates `docs/wiki/overview.md` (project scope, core business flow, and single-source mapping) and expands on demand into `docs/wiki/business/` and `docs/wiki/tech/` (keeping tech pages focused on boundaries, cross-cutting invariants, and source pointers rather than copied schemas or API payloads). Reusable external contracts stay physically isolated in `docs/raw/` so stale raw docs do not pollute wiki searches. Keep references specific to one change with its work item.

**After a merge or release.** In `sync` mode the agent idempotently checks the code and tests on the latest base branch, then updates only affected business rules, tech invariants, overview mappings, or design decisions. It records the causes of rework or rollbacks in `lessons.md` with links to the work items. It can also document earlier commits made outside SDD.

**The next change.** Before drafting a spec, planning or investigating a bug, the agent checks the index and past lessons, then reads the relevant topics. For example, before adding a Pay button to order history, try a read-only query.

> Use wuxi-sdd-wiki in query mode. Why do we check the original payment after a timeout? What did the previous test miss? Cite the sources and suggest acceptance criteria for retrying from order history. Leave files untouched.

**Using the wiki on its own.** Even without a new feature, you can ask the agent to run `wuxi-sdd-wiki` in `init` mode to index existing docs in place. It checks domain terms, module boundaries and design decisions against the code and flags discrepancies for the team to resolve.

Here’s where to look in the [duplicate charge example](examples/payment.md).

| Question | Where to look |
| --- | --- |
| How did we reproduce it? Which rerun passed? | Specs, reviews and test logs in `workitems/<id>/`. The `inputs/` subdirectory holds material specific to that change, and `evidence/` stores multi-round reproduction logs or performance retrospectives when needed. |
| Which orders allow one charge? Which payment do we query after a timeout? | Domain rules, API contracts and design decisions in `docs/wiki/`, with sources. |
| How does the provider define a payment status? | Use `ingest` to keep reusable references in `docs/raw/` with versions and sources. Keep only redacted summaries of sensitive material. |
| What did an earlier test miss? | `docs/wiki/lessons.md` records the cause of rework, its scope and the work items involved. |

When a pattern recurs (by default, three occurrences across work items) or a serious incident or rollback occurs, the agent proposes a change. The team decides whether to update module documentation, project rules or templates. Use `lint` to find broken links, stale pages and lessons awaiting review.

## Already have the skills globally?

If your client already provides all 16 skills (including `wuxi-sdd-shared`), install just the project config files (`.sdd/worktree.conf` and `.sdd/agent-routing.yaml`). Add `--standalone` only if teammates without global skills also need read-only copies under `.sdd/`. Without `--with-skills`, the check looks for the resolver specified by `SDD_RESOLVE`, then project and global skills under `.agents`, `.cursor`, `.claude`, and `.codex`, then standalone files. It checks the files without starting your client.

```sh
bash ../wuxi-sdd/scripts/install-to-project.sh .
bash ../wuxi-sdd/scripts/install-to-project.sh . --doctor
```

Run these commands at the root of your target worktree. For global skills, set the resolver to `"$HOME/.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh"`. Standalone installs use `.sdd/scripts/sdd-resolve.sh`. See the [shared skill](skills/wuxi-sdd-shared/SKILL.md) for other clients.

```sh
export SDD_RESOLVE=.agents/skills/wuxi-sdd-shared/scripts/sdd-resolve.sh
"$SDD_RESOLVE" path templates/workitem/tasks.md
"$SDD_RESOLVE" worktree status
```

Overrides in the current worktree’s `.sdd/` take precedence file by file. Review custom scripts before allowing a single invocation. Keep the worktree if commits were added after the merge. Even with `--merged`, removing a branch checks its tip. For a squash or rebase, independently verify the original full head ID from the merged PR. See [cleanup rules](skills/wuxi-sdd-shared/protocol/WORKSPACE_ISOLATION.md).

## Update, restore or uninstall

Preview the new package, then repeat the original installation command. The installer keeps your existing `worktree.conf` and `agent-routing.yaml`. It backs up changed managed files under the Git directory and prints the location. If a check fails after installation, compare backups before restoring files. There is no automatic rollback.

After upgrading from 0.10.x, check for old copies with `doctor`. If any remain, preview cleanup first. Standalone users should repeat the installation with `--standalone`.

```sh
bash ../wuxi-sdd/scripts/install-to-project.sh . --prune-legacy --dry-run
```

Review the list before running the command again without `--dry-run`. Cleanup backs up and removes only files matching a known 0.10.x layout, path and SHA-256 digest. It keeps customizations, standalone copies and files of uncertain origin. Review differences and repeat `bash ../wuxi-sdd/sdd.sh doctor`. Include deletions on the base branch so new worktrees do not restore old files.

To uninstall, use your preview or Git history to identify installed copies. Restore previous files as needed. Keep the project constitution, work items, wiki, local configuration and active worktrees. Remove the added ignore rule only when you no longer need it.

## Worktrees and diagrams

- The [worktree helper](skills/wuxi-sdd-shared/protocol/WORKSPACE_ISOLATION.md) reads six plain-text settings. Use an ignored relative directory, `@home/...` or `@sibling/...`. Local sync is off by default and accepts only non-sensitive regular files ignored at both ends. Review local changes before moving, merging or cleaning up a worktree.
- To use [Wuxi Fig](https://github.com/foxLumen/wuxi-fig), install it separately. Set `skill: wuxi-fig` and `trigger: always` in the existing `diagrams` section of `.sdd/agent-routing.yaml`. Routing never downloads skills and falls back to inline diagrams if the skill is unavailable.
- Redistribute project files with `wuxi-sdd-shared/LICENSE` and `wuxi-sdd-shared/THIRD_PARTY_NOTICES.md` (or `.sdd/LICENSE` and `.sdd/THIRD_PARTY_NOTICES.md` when using `--standalone`). Include the [MIT license](LICENSE) with any standalone skill.

## When to use Wuxi SDD

From the first feature onward, your team can trace why a rule exists and which tests cover it. Use the wiki skill on its own to organize project knowledge. When developing features in parallel, give each one a separate worktree.

| If you need to… | Start with |
| --- | --- |
| Break a feature spec into a plan and tasks | [Spec Kit](https://github.com/github/spec-kit) |
| Review changes against existing specs and archive them | [OpenSpec](https://github.com/Fission-AI/OpenSpec) |
| Guide an agent through test-driven development and task reviews | [Superpowers](https://github.com/obra/superpowers) |
| Verify the implementation and tests against each requirement, then reuse business rules and debugging lessons | [Wuxi SDD workflow](skills/wuxi-sdd-shared/protocol/SDD_PROTOCOL.md) |

Use `wuxi-sdd-sketch` for clear changes with no new design decisions, regardless of file count. Use `wuxi-sdd-specify` to define rules, compare designs or coordinate modules, and `wuxi-sdd-loop` to investigate or fix bugs. For low-risk sketches that pass on the first run without mandatory review or formal verification, commit `sketch.md` and `meta.yaml` with the change. Loop reuses valid evidence.

New installations default to `policies.review_policy: risk`. Upgrades preserve project settings. Either `always` or legacy `require_independent_review: true` requires independent review and formal verification for every work item. High-risk changes and extended flows always require independent review. Disclose degraded self-review and obtain an independent decision. Before merging, check evidence, required approvals and authorization. Keep the worktree if verification failed or sign-off is pending.
