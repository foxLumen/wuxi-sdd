# Two scans of one booking code

[Home](../README.md) · [简体中文](reservation.zh-CN.md)

Two staff members scan booking R-204 at once. Even if one sees “checked in” and the other sees “already used,” the service might have written two rows. Check the database after both transactions finish.

## Acceptance criterion

Record this as `AC-001` in `spec.md`. For two simultaneous scans of a valid, unused code, both conditions must hold.

- Exactly one scan succeeds and the other returns “already used.” Either scan can win.
- The booking is marked as used and exactly one new check-in exists for it.

![Two scans of one booking. A succeeds, B gets an already-used response and the check-in count increases from zero to one.](../images/check-in.en.svg)

## Implementation and tests

In `plan.md`, `PLAN-001` updates the booking only while it is valid and inserts the check-in in the same transaction. Task `T-001` in `tasks.md` calls for reproducing the duplicate write before changing the implementation.

| TEST-ID | AC | Type | Assertion |
| --- | --- | --- | --- |
| TEST-001 | AC-001 | unit | A previously used code cannot create another check-in |
| TEST-002 | AC-001 | integration | Release both requests from the same barrier. Check both responses and count the rows after commit |

Use `review.md` to record whether the test really runs concurrently, whether it uses this worktree’s test database and whether both requests could write a row.

## Keep the first failure

This fictional excerpt from `verify-log.md` illustrates the IDs. For a real run, also record the time, command, exit code and redacted artifacts. Leave unrun checks pending with no evidence ID.

| TEST-ID | AC | Type | EVID-ID | Observation |
| --- | --- | --- | --- | --- |
| TEST-002 | AC-001 | integration | EVID-001 | First run failed. The database gained two rows |
| TEST-001 | AC-001 | unit | EVID-002 | After the fix, a used code produced no new row |
| TEST-002 | AC-001 | integration | EVID-003 | After the fix, one success, one rejection and one new row |

The final `verify.md` references `TEST-001 / EVID-002` and `TEST-002 / EVID-003`. The original failure remains in the log under `EVID-001`.
