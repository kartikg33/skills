# Specification-driven practices

Purpose: keep the intended outcome authoritative without creating a
specification bureaucracy. A specification is a tool for understanding and
verification, not a deliverable in itself.

## What a specification must answer

1. What problem are we solving, and for whom?
2. What is different when the work is complete?
3. What is in scope and out of scope?
4. What must not change?
5. Which interfaces bound the solution?
6. How will we know the outcome was achieved?

If any answer is missing, write it down before implementing. If an answer
requires human judgement, ask.

## Write observable criteria

Criterion text describes a result, not a command or a code change.

Weak: "Add caching to the customer endpoint."
Better: "Repeated requests for unchanged customer data avoid database queries."

A good criterion is:

- observable by test, contract comparison, or named reviewer;
- stable, with an `AC-<number>` id;
- small enough to fail or pass unambiguously;
- traceable to one or more evidence records.

## Scale to risk

| Change | Specification | Evidence |
|---|---|---|
| One-line fix | Note in task, one criterion | One regression test run |
| Small feature | Short spec, 2-5 criteria | Focused tests, relevant existing suite |
| Medium change | Full spec, interfaces, decisions | Tests, contract check, build/lint |
| Large or risky | Detailed spec, migration and security notes | Full suite, contract baseline, staged verification |

Documentation effort should never exceed the effort of the change itself.

## One source of truth

Keep `outcome.json` and any Markdown specification in sync. When requirements
change, update criteria, tests, interfaces and evidence expectations together.
Duplicated but divergent requirements are worse than no duplication.

## Controlled changes

Never change these to make work pass:

- acceptance criteria or their expected results;
- tests or assertions;
- public interfaces and schemas;
- scope and architectural constraints;
- existing behaviour that must be preserved.

When a change seems necessary, record the conflict, impact, alternative and
approver in a decision record before editing artefacts.

## Useful checks

```bash
python3 scripts/validate_spec.py outcome.json
python3 scripts/validate_spec.py docs/specifications/feature-name.md
```

PASS means required sections exist, not that the specification is good.
Judge quality yourself.
