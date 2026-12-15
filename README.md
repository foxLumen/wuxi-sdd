# Wuxi SDD · 吾析

**English** · [简体中文](README.zh-CN.md)

Wuxi SDD is a set of **spec-driven development skills for coding agents**. Teams maintaining a Git project can use it to take a feature from requirements to release. They can also use it independently to map an existing codebase so new teammates can find business rules, design decisions and lessons from past incidents.

- **Develop and release a change.** Analyze requirements, design a solution, break it into tasks, implement it and review the code. Check test results against acceptance criteria, review the rollback plan and record smoke tests and observations after deployment.
- **Map an existing project.** Ask the agent to document domain terms, business rules, module boundaries and design decisions, even without a new feature to build. The project wiki cites sources and flags discrepancies between docs and code for the team to resolve.
- **Reuse what the team learned.** Record the causes of rework, debugging steps and rollbacks in `docs/wiki/lessons.md`. A different developer or agent can look up those lessons before planning the next change to that module.

[Install in your project](#install-in-your-project) · [How the project wiki works](guide.md#how-the-project-wiki-works) · [All 15 skills](skills/INDEX.md)

## Could a new Pay button bring back a duplicate charge bug?

A customer taps Pay, waits for the page to time out and taps again. In this simulation, the order says “Paid” but the provider recorded two charges. The first charge succeeded and the response never reached the merchant.

After the fix, the second tap only checks the original payment, `P-42`.

![Payment sequence after a timeout. Checkout sends two requests. The merchant asks for a charge on the first tap and checks the original payment on the second.](images/payment.en.svg)

The test log keeps the failed run and the passing rerun. After the merge, the team records a **business rule** on the payments wiki page. An order paid in full allows at most one successful charge. A separate **testing lesson** explains why the test must count charges by order at the provider. Checking the order status alone misses duplicates.

Later, a teammate adds a Pay button to the order history page. Those notes suggest a test that spans both pages. If the first tap was at checkout and the second was in order history, can both pages find the same payment?

[See the acceptance criterion, failed run and rerun](examples/payment.md)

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
