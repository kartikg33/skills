---
name: outcome-driven-development
description: >
  Deliver software outcomes rather than merely completing coding tasks.
  Combines Specification-Driven Development (SDD), Test-Driven Development
  (TDD), and Interface-Driven Development (IDD) into a lightweight,
  evidence-based engineering workflow. Use when implementing features,
  fixing bugs, changing existing systems, designing APIs, building tools,
  or making architectural changes. Keeps the intended outcome, acceptance
  criteria, expected behaviour, and interface contracts authoritative
  throughout implementation. Keeps scope narrow and stops when acceptance
  passes.
license: Apache-2.0
compatibility: opencode, claude-code, openai-codex
metadata:
  domain: engineering-workflow
  disciplines: sdd, tdd, idd
---
<!--
Copyright 2026 Kartik Gohil
SPDX-License-Identifier: Apache-2.0
-->

# Outcome-Driven Development (ODD)

## 1. Contract

Deliver the intended outcome, not just code or a completed task. The agent
executes within agreed boundaries; it does not decide what counts as success.

**Definition of done:** evidence that the intended outcome was achieved, not an
assertion that implementation finished.

Keep four things authoritative throughout the work:

- the intended outcome and acceptance criteria;
- expected behaviour;
- interface contracts and schemas;
- the system's existing invariants.

`SDD + TDD + IDD = ODD`. Use the helpers in section 4 only as guardrails. They
expose drift; they do not replace engineering judgement.

## 2. Invariants

| Invariant | Rule |
|---|---|
| Outcome | Understand the problem and observable result before changing code. |
| Evidence | Do not claim a check passed unless you ran it and recorded the real result. |
| Contracts | Do not change public interfaces to make implementation easier. |
| Proportionality | Scale spec and verification to risk. Small changes get small process. |
| Lean execution | Trace entry point through owning layers. Reuse a fitting seam. Omit polish, modes, providers, extensibility, config, dependencies, services, migrations and new surfaces unless acceptance or lifecycle requires them. State material tradeoffs. |
| Stop condition | Stop when acceptance criteria pass; report only material gaps and their trigger. |
| Change control | Never weaken acceptance criteria, tests, contracts, scope or preserved behaviour to pass. Seek approval for controlled changes. |

For minor gaps, state a bounded assumption and continue. For material gaps in
outcome, contract or verification, call them out before implementation.

## 3. Workflow

Load only the reference needed for the current stage. For trivial work, several
stages can happen inline; do not create documents for their own sake.

| Stage | Do | Gate | Detail |
|---|---|---|---|
| 1. Outcome (SDD) | State problem, user/system outcome, in scope, non-goals, constraints and verification for each criterion. For non-trivial work, write `outcome.json`; trivial work may stay inline. | No material ambiguity remains. | [sdd-practices.md](references/sdd-practices.md), [outcome-spec.md](templates/outcome-spec.md) |
| 2. Existing system | Trace the request from entry point through layers owning the invariants. Find conventions, dependencies, tests and contracts. | Coherent end-to-end path identified. | Repository itself |
| 3. Specification (SDD) | Write a concise spec only when the change warrants it. Keep one source of truth with `outcome.json`. | Criteria observable, IDs stable, gaps stated. `validate_spec.py` | [outcome-spec.md](templates/outcome-spec.md), [decision-record.md](templates/decision-record.md) |
| 4. Interfaces (IDD) | Inventory affected boundaries, schemas, inputs, outputs, errors and compatibility. Name contract artifacts. | Gaps named; no invented interface. `check_interfaces.py` | [idd-practices.md](references/idd-practices.md) |
| 5. Tests (TDD) | Write tests for behaviour and failure cases before implementation. Confirm the expected failure where practical. | Each criterion has a verification method. `check_acceptance.py` | [tdd-practices.md](references/tdd-practices.md) |
| 6. Implementation | Make the smallest coherent change across owning layers. Preserve behaviour. Keep the system runnable. Run relevant tests as you go. | Diff stays in scope; no speculative surface. `check_scope.py` | Section 4 |
| 7. Verify | Exercise the path with focused proof. Run project tooling for tests, types, lint, build, schemas and contracts as relevant. Record real commands and exit codes. | Every required criterion is evidence-backed. `check_tdd.py`, `check_evidence.py` | [verification-guidelines.md](references/verification-guidelines.md) |
| 8. Report | Summarise outcome, changes, evidence, limitations and follow-up trigger. | Gate result stated honestly. `generate_report.py` | [verification-report.md](templates/verification-report.md) |

Script names in the gate column are defined in section 4: `validate_spec.py`,
`check_interfaces.py`, `check_acceptance.py`, `check_scope.py`, `check_tdd.py`,
`check_evidence.py` and `generate_report.py`.

## 4. Verification helpers

Helpers are optional, composable, stdlib-only checks. They do not install
tools, invent test runners or grant approval. Use existing repository tooling;
do not introduce OpenSpec, Spec Kit or another specification framework as a
prerequisite. Skip helpers for trivial work; project tooling is sufficient.

| Script | Catches |
|---|---|
| `validate_spec.py` | Missing intent sections, unstable criterion IDs, vague placeholders |
| `check_acceptance.py` | Criteria with no verification method or evidence |
| `check_interfaces.py` | Declared contracts missing or drifted; command checks stay inert unless authorized |
| `check_tdd.py` | Heuristic scan for missing tests, weakened assertions and test-only fixes |
| `check_scope.py` | Diff drift against declared scope and destructive edits |
| `check_evidence.py` | Claims without structured execution records |
| `generate_report.py` | Aggregated definition-of-done gate |

```bash
# Before implementation
python3 scripts/validate_spec.py outcome.json

# During implementation
python3 scripts/check_acceptance.py outcome.json
python3 scripts/check_scope.py outcome.json

# Before completion
python3 scripts/check_tdd.py --outcome outcome.json
python3 scripts/check_interfaces.py outcome.json
python3 scripts/check_evidence.py outcome.json --evidence .odd/evidence.json

# Final report
python3 scripts/generate_report.py outcome.json \
  --evidence .odd/evidence.json --checks-dir .odd/checks \
  --out verification-report.md
```

Every script writes JSON to stdout and diagnostics to stderr. Use `--human` for
human-only output. Exit codes: `0` PASS, `1` WARN, `2` FAIL, `3` ERROR. WARN and
FAIL are never converted to success. Save each JSON report to `.odd/checks/`.

An evidence record needs a real command plus an integer `exit_code`, or a named
human reviewer plus a pass result. Prose such as "tests passed" is not evidence.
Commands inside `outcome.json` are inert unless `--allow-commands` is passed to
`check_interfaces.py`. Never authorise a command you have not read.

## 5. Definition of done

Use [verification-report.md](templates/verification-report.md) for the full
checklist. Minimum gate:

- [ ] Outcome, non-goals and acceptance criteria stated; material gaps called out.
- [ ] Relevant spec and interface contracts present or absence stated.
- [ ] Expected behaviour verified by tests or named manual proof.
- [ ] New and relevant existing tests pass; no weakened tests or assertions.
- [ ] End-to-end path exercised with focused proof; system stayed runnable.
- [ ] Checks actually executed; real exit codes recorded as evidence.
- [ ] Scope controlled; no speculative surface, polish or unnecessary dependency.
- [ ] Limitations and unverified areas stated.
- [ ] Stop condition reached; follow-up trigger stated if any.

Not every item needs a new artefact or automated test. Explain exceptions.

## 6. Drift review and reporting

Before completion, answer explicitly:

1. Are we still solving the original problem?
2. Did we add work that does not contribute to the outcome?
3. Did requirements silently change?
4. Are we optimising implementation details instead of user value?

Put answers in `outcome.json` under `drift_review` keys `"1"` to `"4"`. Report
implemented, tested, verified, assumed and unverified work separately.

## 7. On-demand material

- [sdd-practices.md](references/sdd-practices.md) — observable criteria, risk-scaled specs, controlled changes.
- [tdd-practices.md](references/tdd-practices.md) — red/green/refactor, test levels, bug fixes.
- [idd-practices.md](references/idd-practices.md) — interface inventory, baselines, breaking changes.
- [verification-guidelines.md](references/verification-guidelines.md) — evidence records, exit codes, drift review.
- [feature-example.md](examples/feature-example.md) — feature work with evidence.
- [bugfix-example.md](examples/bugfix-example.md) — defect reproduction and regression fix.
