# Test-driven practices

Purpose: make expected behaviour explicit before implementation, then use
tests as executable evidence of that behaviour.

## Red, green, refactor

**Red.** Write a test for one observable behaviour. Include failure and edge
cases. Run it and confirm it fails for the expected reason — not because of a
typo, missing fixture or import error.

**Green.** Implement the smallest change that makes the test pass. Do not add
unrelated behaviour.

**Refactor.** Improve structure without changing behaviour. Re-run the same
tests afterwards.

## Test levels

| Level | Use for |
|---|---|
| Unit | isolated logic and edge cases |
| Integration | interaction between components, caches, persistence |
| Contract | API, CLI, event, schema and tool boundaries |
| End-to-end | important user journeys |
| Regression | behaviour that previously broke |
| Security / performance | relevant risk-driven checks |

Choose levels by risk. Do not add a large framework to a project that has none;
a small, explainable approach is better than an abandoned heavyweight stack.

## Bug fixes

1. Reproduce the defect with a failing test where practical.
2. Confirm the failure matches the reported symptom.
3. Fix the cause, not the symptom.
4. Re-run the regression test and the relevant existing suite.

A bug fix without a regression test is a warning, not evidence of a fix.

## Never

- delete a failing test to make a suite green;
- weaken assertions or reduce coverage to hide a defect;
- change expected results without proving the old expectation was wrong;
- mock away the behaviour under test;
- change production code to satisfy an incorrectly designed test.

## What the checker can and cannot do

`scripts/check_tdd.py` scans the diff for new symbols without test references,
removed assertions, tests modified alongside implementation, and bug fixes
without regression tests. It is a warning-based heuristic.

Git history cannot prove that a test was written before the implementation.
Test presence cannot prove that tests were read, meaningful, or complete.
Review findings manually and record your reasoning in the report.
