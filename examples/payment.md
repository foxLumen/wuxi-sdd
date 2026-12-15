# Two taps on Pay. How do we check for a single charge?

[Home](../README.md) · [简体中文](payment.zh-CN.md)

This fictional regression test covers an order paid in full. It uses a simulated payment provider. No money changes hands.

The customer taps Pay. The provider records a successful charge, but its reply never reaches the merchant. The page times out and the customer taps again. The old code treated the timeout as a failure and created a new payment for the same order. Both charges succeeded. The order table still showed a single row marked “Paid.”

## Define the acceptance criterion

In `spec.md`, `AC-001` covers this specific case. The first charge succeeded, but the merchant still has payment `P-42` marked as pending. On the second tap, the merchant checks `P-42`. Once the provider confirms success, the page shows “Paid” and the provider has exactly one successful charge for the order.

![After the fix, the first response is lost. The second tap checks payment P-42 and the provider confirms it was paid.](../images/payment.en.svg)

What if the provider still has no result? Leave the message and timing of the next check as open questions. This test does not cover that case.

## Reproduce the bug and fix it

In `plan.md`, `PLAN-001` keeps the original payment ID and pending status after a timeout. Task `T-001` in `tasks.md` calls for reproducing the duplicate charge before changing how the second tap works.

| Test | Criterion | Type | What to check |
| --- | --- | --- | --- |
| TEST-001 | AC-001 | unit | If a payment is pending, query it without requesting another charge |
| TEST-002 | AC-001 | integration | Let the test provider record the charge and drop the reply. Tap again. Check the status query, the page and the successful charge count for the order |

In `review.md`, record whether the test drops the response after the charge or drops the request before it reaches the provider. Only the first case reproduces this bug.

## Keep the failed run

This excerpt illustrates `verify-log.md`. Real runs also need the time, command, exit code and redacted artifacts. Mark unrun tests as pending and leave their evidence IDs blank.

| Test | Criterion | Type | Evidence | Observation |
| --- | --- | --- | --- | --- |
| TEST-002 | AC-001 | integration | EVID-001 | First run failed. The page said “Paid” and the provider recorded two charges |
| TEST-001 | AC-001 | unit | EVID-002 | After the fix, the second tap only checked P-42 |
| TEST-002 | AC-001 | integration | EVID-003 | Rerun passed. The page said “Paid” after checking P-42. The provider recorded one charge |

The final report in `verify.md` cites `TEST-001 / EVID-002` and `TEST-002 / EVID-003`. The original failure remains in the log under `EVID-001`.

## When another page adds a Pay button

After the merge, use `wuxi-sdd-wiki` to check the implementation and test results before updating two records.

- **Domain page.** An order paid in full allows at most one successful charge. After a timeout, check the original payment. Link the change and its spec.
- **Debugging lesson in `docs/wiki/lessons.md`.** Identical order states can hide different charge counts. Drop the reply in the regression test and count successful charges by order at the provider. Reference the work item and the failed run.

Later, the team adds a Pay button to the order history page. Before drafting the spec, the agent can look up those records and ask a more specific question.

> If the first tap was at checkout and the second was on the order history page, can both pages find the same pending payment?

A test that starts on one page and ends on the other can now check the same rule across both entry points.
