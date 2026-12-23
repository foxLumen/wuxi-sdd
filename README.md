# Wuxi SDD · 吾析

**English** · [简体中文](README.zh-CN.md)

Wuxi SDD is a **spec-driven development plugin for coding agents**. Teams turn requirements into acceptance criteria that guide design, implementation, review and testing. After deployment, they check the results against those criteria.

**From the first feature, your team keeps domain knowledge and engineering lessons in Git.** After a merge, the agent checks the code and tests, then updates the project wiki with business rules, API contracts and the reasons behind design decisions. After rework or a rollback, it records what went wrong, how the team diagnosed it and what to test next time.

**The agent checks those records before drafting the next spec.** A teammate starting a fresh session can turn existing constraints and previously missed test cases into acceptance criteria for the new feature.

You can also use the wiki on its own to document domain knowledge, trace a decision or check the docs against the code.

[Install in your project](#install-in-your-project) · [How the project wiki works](guide.md#how-the-project-wiki-works) · [All 16 skills](skills/INDEX.md)

## The order says “Paid.” Why did the test fail?

In this simulation, a customer taps Pay, waits for the page to time out and taps again. The order says “Paid”, but the provider recorded two charges. The first charge succeeded and its reply never reached the merchant.

After the fix, the second tap only checks the original payment, `P-42`. The red arrow points back to the merchant. The × marks the reply lost in transit. [Watch the sequence step by step](images/payment.en.gif)

![The provider charges the customer but the reply is lost. The second tap checks the original payment, which the provider confirms is paid.](images/payment.en.svg)

The payments wiki states that an order paid in full allows at most one successful charge. The team adds a testing lesson to `docs/wiki/lessons.md`. **Order status alone can hide duplicate charges. Count successful charges for that order at the provider.**

Later, a teammate adds a Pay button to order history. Before writing code, they use both records to add an acceptance criterion.

> If checkout times out after a successful charge and the customer retries from order history, the merchant must check the original payment. The provider must record exactly one successful charge for that order.

[See the acceptance criterion, failed run and rerun](examples/payment.md)

## Install in your project

The skills and templates are in Chinese.

> Install Wuxi SDD from <https://github.com/foxLumen/wuxi-sdd> in this project. Run `sdd.sh init --dry-run` first. If no local edits would be overwritten, run `sdd.sh init`. Leave the changes uncommitted.

Or run these commands from the target Git project root. If you already have a copy in `../wuxi-sdd`, use only the second line.

```sh
git clone --depth 1 https://github.com/foxLumen/wuxi-sdd.git ../wuxi-sdd &&
bash ../wuxi-sdd/sdd.sh init
```

`init` installs 16 skills (15 workflow skills plus `wuxi-sdd-shared` holding protocols, templates, baselines and the worktree script) and minimal `.sdd/` project config files. A warning about missing files on the base branch (default `master`) still lets you try the skills here. A new worktree only gets committed files. See the [installation guide](guide.md).

## Try it with your first feature

Reopen the project in an agent that reads `.agents/skills/`. You can discuss the first requirement before committing the installation files.

> Use wuxi-sdd-sketch to explore a checkout timeout. An order paid in full allows at most one successful charge. Check existing rules and API contracts, then list acceptance criteria and open questions. Reply in chat only. Leave files and branches untouched.

- Use [wuxi-sdd-wiki](skills/wuxi-sdd-wiki/SKILL.md) independently to document a provider contract, trace a design decision or check docs against code. Existing docs can stay in place.
- Once the base branch includes the installation files, use `wuxi-sdd-specify` to write a formal spec in a separate Git worktree. You can work on several features in parallel.
- For intermittent anomalies or bug fixes, use `wuxi-sdd-loop` to capture the initial incident context and reproduction conditions first, then verify before-and-after evidence when fixing.
- For performance optimizations or regression fixes, capture a pre-change baseline, keep per-round data with independent correctness checks, and summarize results in `evidence/README.md`. Append retests or changed timing boundaries as new experiment groups within the active work item, keep evidence separate for later work items after merge or closeout, and link each report from the wiki index. Ordinary changes add no extra files.
- For a release, `wuxi-sdd-release-review` checks the rollback plan and records smoke tests and observations after deployment.

[Skill index](skills/INDEX.md) · [Setup and tool comparison](guide.md) · [Privacy](PRIVACY.md) · [Security](SECURITY.md) · [Contributing](CONTRIBUTING.md) · [MIT license](LICENSE) · [Spec Kit attribution](THIRD_PARTY_NOTICES.md)
