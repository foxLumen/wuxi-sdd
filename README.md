# Wuxi SDD · 吾析

Turn a requested change into a specification, a testable plan, an independent review and a verified delivery. The 15 skills, templates and workflow guidance are in Chinese. [中文使用指南](README.zh-CN.md) · [Skill selection](skills/INDEX.md) · [Example](examples/reservation.md)

## Try it in a disposable project first

Use a trusted checkout with a commit, Bash 3.2+, standard Unix tools and recent Git (2.30+ recommended). Run from this package root. Set PROJECT to your intended Git worktree root.

```sh
: "${PROJECT:?Set PROJECT to your project root first}"
./scripts/install-to-project.sh "$PROJECT" --with-skills --dry-run
./scripts/install-to-project.sh "$PROJECT" --with-skills
(cd "$PROJECT" && .sdd/scripts/sdd-worktree.sh status)
```

Review the preview before running the second command. Set `SDD_BASE_BRANCH` in `.sdd/worktree.conf` to the integration branch before creating worktrees. Configuration is text only. Omit `--with-skills` if your agent already provides the skills.

- The installer copies project assets into `.sdd/` and adds `.worktrees/` to `.gitignore` when absent. The optional skills go in `.agents/skills/wuxi-sdd-*/`.
- Both installation modes copy `.sdd/LICENSE` and `.sdd/THIRD_PARTY_NOTICES.md`. Keep these notices with redistributed files. For a standalone skill, include the [MIT license](LICENSE) with its directory.
- Use an ignored project directory, `@home/...` or `@sibling/...` for `create --dir` and `SDD_WORKTREE_DIR`. Absolute paths, parent traversal, Git metadata directories and symlinks are rejected. Sync only files ignored at both ends. The full path is checked for credential directories and common key files.
- For an update, repeat the preview and install. Existing routing and worktree configurations are preserved. Different managed files are backed up under the Git directory before replacement. The installer prints the location. Compare the backup with the new files before restoring individual files. A failed post-install check does not roll back copies.
- For removal, review the preview against your installation record or version control. Remove only installed copies and restore pre-existing files from the backup. Keep project policies, work items, knowledge, custom settings and active worktrees. Remove the ignore entry only if the installer added it and you no longer need it.
- The supported entry point for this build is the project installer on macOS. Client discovery, marketplace installation, other operating systems and online services are not certified. Plugin manifests alone do not register a marketplace.

## Start small

Ask your agent to sketch a change. For larger changes use specify → plan → tasks → implement → review → verify. Approve branch operations separately. Keep merge and cleanup under your control. Automatic migration of an existing worktree is disabled. Keep the original checkout until local files, staged changes and history are accounted for.

Diagram output falls back to inline Mermaid. To disable external drawing skills, set `diagrams.skill` to `none`. To use Wuxi Fig, install it separately and set the field to `wuxi-fig`. The setting routes an agent, it does not download software.

[Privacy](PRIVACY.md) · [Security](SECURITY.md) · [Contributing](CONTRIBUTING.md) · [Third-party notices](THIRD_PARTY_NOTICES.md) · [MIT](LICENSE)

Maintained by harry.ran · [Contact](mailto:cchr01@proton.me)
