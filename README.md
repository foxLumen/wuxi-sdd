# Wuxi SDD · 吾析

**English** · [简体中文](README.zh-CN.md)

Wuxi SDD is a set of **spec-driven development skills for coding agents**, built for developers and teams maintaining a Git project over time.

Your agent looks up business rules and design decisions before breaking a feature into tasks. Before merging, you can check each acceptance criterion against code review notes and test results. The project wiki keeps debugging lessons for the next change.

## Two taps on Pay. How many charges?

In this regression test, the provider charges the customer, but the response never reaches the merchant. The page times out and the customer taps Pay again. The order status looks right. The simulated provider shows two successful charges.

After the fix, the second tap checks the original payment. The test log keeps the failed run and the passing rerun. After the merge, the agent records two things for future work.

- **Business rule, in the project wiki.** This type of order is paid in full and allows at most one successful charge.
- **Debugging lesson, in `docs/wiki/lessons.md`.** When simulating a timeout, count successful charges at the provider. Checking the order status alone misses duplicates.

Later, you add a Pay button to the order history page. A different agent can look up those notes and suggest a test across both pages. If the first tap was at checkout and the second was in order history, can both pages find the same payment?

[Sequence diagram after the fix](images/payment.en.svg) · [From the failed run to the next acceptance test](examples/payment.md)

## Install in your project

The skills and templates are in Chinese.

> Install Wuxi SDD from <https://github.com/foxLumen/wuxi-sdd> in this project. Run `sdd.sh init --dry-run` first. If no local edits would be overwritten, run `sdd.sh init`. Leave the changes uncommitted.

Or run these commands from the target Git project root. If you already have a copy in `../wuxi-sdd`, use only the second line.

```sh
git clone --depth 1 https://github.com/foxLumen/wuxi-sdd.git ../wuxi-sdd &&
bash ../wuxi-sdd/sdd.sh init
```

`init` installs 15 skills and the `.sdd/` project files. A warning about missing files on the base branch (default `master`) still lets you try the skills here. A new worktree only gets committed files. See the [installation guide](guide.md).

## Try it on an existing project

Reopen the project in an agent that reads `.agents/skills/`. Start with a read-only question.

> Use wuxi-sdd-sketch to find out how this project handles payment timeouts. Check the project wiki and past lessons if available, then compare them with the code. Cite your sources, flag open questions and suggest missing tests. Leave files and branches untouched.

- For a cross-module feature, start with `wuxi-sdd-specify` to define scope and acceptance criteria. Separate Git worktrees let you develop changes in parallel.
- For a bug, use `wuxi-sdd-loop` to reproduce it, fix the code and rerun the tests.
- For a release, `wuxi-sdd-release-review` checks the rollback plan and records smoke tests and observations after deployment.
- When joining an existing project, use [wuxi-sdd-wiki](skills/wuxi-sdd-wiki/SKILL.md) on its own to document domain terms, API contracts and past decisions. See [how the project wiki works](guide.md#how-the-project-wiki-works).

[Skill index](skills/INDEX.md) · [Setup and tool comparison](guide.md) · [Privacy](PRIVACY.md) · [Security](SECURITY.md) · [Contributing](CONTRIBUTING.md) · [MIT license](LICENSE) · [Spec Kit attribution](THIRD_PARTY_NOTICES.md)
