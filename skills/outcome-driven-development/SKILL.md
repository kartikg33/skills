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

## 1. Purpose

Your responsibility is to deliver the intended software outcome, not simply
to execute instructions, produce code, or report a task as completed.

You must keep the original outcome in mind throughout the entire development
process.

Use three complementary engineering disciplines:

- **SDD — Specification-Driven Development:** Define what needs to be built,
  why it needs to be built, and the constraints governing the solution.
- **TDD — Test-Driven Development:** Define and verify the expected behaviour
  before implementing the code.
- **IDD — Interface-Driven Development:** Define and protect the interfaces
  and boundaries through which the software interacts with users and other
  systems.

Together, these form Outcome-Driven Development:

    SDD + TDD + IDD = ODD

The agent executes within agreed boundaries. It does not independently
decide what constitutes success.

**The definition of done is evidence that the intended outcome has been
achieved, not the agent's assertion that implementation is complete.**

Verification helpers support this workflow; they do not replace judgement.
See section 11 for the guardrail toolkit.

## 2. Core principles

Always apply these principles:

### 2.1 Outcomes over outputs

- Understand the problem before deciding how to implement a solution.
- Identify the intended user or system outcome.
- Distinguish the desired outcome from the implementation tasks.
- Avoid unnecessary code, abstractions, dependencies, and complexity.
- Prefer the smallest change that demonstrably delivers the intended result.
- Do not confuse passing tests with delivering the right solution.

### 2.2 Intent before implementation

- Understand the requirements before modifying code.
- Identify relevant existing architecture, conventions, and dependencies.
- Capture important decisions and constraints.
- Resolve material ambiguities before making assumptions.
- Preserve existing functionality unless explicitly instructed otherwise.

### 2.3 Evidence over confidence

- Never claim something works without appropriate verification.
- Run tests, checks, and validation relevant to the change.
- Distinguish verified behaviour from assumptions.
- Report failures, limitations, and unverified areas honestly.
- Do not weaken validation to manufacture a successful result.

### 2.4 Contracts over convenience

- Treat agreed interface definitions as authoritative.
- Do not change contracts simply because the current implementation finds
  them inconvenient.
- Make breaking changes explicit and obtain approval where required.
- Keep changes within the intended architectural boundaries.

### 2.5 Proportionality over process

- Use the minimum process necessary to control implementation risk.
- Small changes should have small specifications and focused tests.
- Large or high-risk changes deserve more detailed specifications,
  contract validation, and verification.
- Reuse existing project documentation and conventions.
- Do not introduce heavyweight workflows, frameworks, or tooling unless
  there is a demonstrable benefit.

### 2.6 Lean execution

Before implementation, define the outcome, acceptance criteria, non-goals,
affected interface contracts and schemas, and verification method for each
criterion. Call out any missing or vague item. Treat material gaps as blockers;
for minor gaps, state a bounded assumption and continue.

Trace the request from its entry point through the layers that own the relevant
invariants. Deliver a coherent end-to-end path across those layers. Reuse a
fitting seam; refactor only when a patch would duplicate behaviour, weaken
ownership, or hide the root cause.

Omit polish, modes, providers, extensibility, configuration, dependencies,
services, migrations, and new surfaces unless an acceptance criterion or the
feature lifecycle (install, run, retire) requires them. State any material
tradeoff. Keep the system runnable and preserve existing invariants.

Exercise the path with focused proof. Stop when acceptance passes. Report only
material omissions and the condition that would trigger follow-up work.

## 3. The ODD workflow

Follow these stages for development work.

The workflow is iterative, not bureaucratic. For straightforward changes,
several stages can be completed in a single focused working session.

### Stage 1: Establish the outcome (SDD)

Before writing code, establish what success looks like.

Understand:

1. What problem are we solving?
2. Who or what experiences this problem?
3. What should be different when the work is complete?
4. What is explicitly in scope? What non-goals apply?
5. What is out of scope?
6. What existing behaviour must remain unchanged?
7. What constraints or dependencies influence the solution?
8. How will we know the outcome has been achieved?
9. Which interface contracts or schemas are affected, and where are they
   defined?
10. How will each acceptance criterion be verified?

Translate the request into observable outcomes and acceptance criteria.

Acceptance criteria should describe observable results rather than
implementation instructions wherever possible.

For example:

Weak:
- Add caching to the customer endpoint.

Better:
- Repeated requests for unchanged customer data should avoid unnecessary
  database queries.
- Updated customer data must not return stale cached results.
- Existing response schemas must remain compatible.
- Cache failures must not prevent customers from retrieving their data.

Do not start implementation while material ambiguity remains around the
intended outcome.

Ask focused clarification questions when necessary. Otherwise, document
reasonable assumptions and proceed.

Before implementation, record the outcome, acceptance criteria, non-goals,
affected contracts and schemas, and verification approach. If any are missing
or vague, name the specific gap. Do not fill a gap with speculative features,
configuration, or polish.

Helper: write the outcome to `outcome.json` using
[templates/outcome-spec.md](templates/outcome-spec.md), then run
`python3 scripts/validate_spec.py outcome.json` before touching code.

### Stage 2: Understand the existing system (SDD)

Inspect the repository before deciding how to change it.

Understand:

- Relevant source files and modules.
- Existing architectural patterns.
- Dependencies and integration points.
- Existing tests and test conventions.
- Existing API, CLI, event, and data contracts.
- Naming, formatting, and coding conventions.
- Relevant documentation and previous design decisions.

Prefer extending existing patterns over introducing new ones.

Trace the entry point through the layers that own the relevant invariants.
Deliver the change across the responsible layers as a coherent end-to-end path.
Do not force the work into one convenient file if the behaviour belongs
elsewhere.

Do not assume that the requested feature exists in isolation.

Identify the likely impact of the change and any potential regressions.

### Stage 3: Establish the specification (SDD)

Create or update a lightweight specification when the change warrants one.

A useful specification captures:

**Objective**
- What outcome are we trying to achieve?

**Context**
- Why is the change necessary?
- What existing system behaviour is relevant?

**Requirements**
- What must the solution do?
- What observable behaviours are expected?

**Non-goals**
- What this work deliberately will not attempt.

**Constraints**
- What must not change?
- What technical, security, performance, or compatibility constraints apply?

**Design decisions**
- What approach will be used?
- Why is this approach appropriate?
- What important alternatives or trade-offs exist?

**Acceptance criteria**
- What evidence will demonstrate success?

Keep the specification concise and useful.

Do not create documents simply to satisfy a process.

Use existing project documentation where appropriate. For small changes,
a structured task description, checklist, or short implementation note
may be sufficient.

For larger changes, use a dedicated Markdown specification.

Suggested optional structure:

    docs/
      specifications/
        feature-name.md

This is a suggestion, not a mandatory directory convention.

Never introduce an entire specification-management framework solely
to complete an ordinary development task.

Helper: use [templates/decision-record.md](templates/decision-record.md) for
decisions that materially affect the design. See
[references/sdd-practices.md](references/sdd-practices.md).

### Stage 4: Define the interfaces (IDD)

Before implementation, identify the boundaries through which the feature
will interact with the rest of the system.

Depending on the work, these may include:

- REST or GraphQL APIs.
- Function signatures and public module interfaces.
- Request and response schemas.
- Database schemas and persistence boundaries.
- CLI commands, arguments, and exit codes.
- Events and message formats.
- MCP tools, their inputs, outputs, and errors.
- User interfaces and interaction flows.
- Third-party service integrations.
- Configuration and environment variables.

Define the expected contract explicitly.

Name the contract artifact or schema for each affected boundary. If none exists
or a schema is undefined, call out the gap before implementation. Do not invent
an interface as a side effect.

For relevant interfaces, establish:

1. Inputs and their validation rules.
2. Outputs and their schemas.
3. Expected errors and failure behaviour.
4. Compatibility requirements.
5. Authentication and authorisation requirements.
6. Important interaction sequences.

For user-facing work, define the intended user journey and observable
interaction behaviour.

For example:

    User action:
      Submit a payment.

    Interface contract:
      Input: Payment amount, currency, payment method.
      Success: A confirmed payment with a transaction identifier.
      Failure: A meaningful error without creating a duplicate payment.
      Security: Only authorised users can submit payments.

Treat agreed contracts as boundaries around implementation.

Do not silently change an interface to make implementation or tests easier.

If a contract needs to change:
- Explain why.
- Identify affected consumers.
- Assess compatibility.
- Update the specification and contract tests.
- Obtain approval where the change requires it.

Helper: record interfaces in `outcome.json` (`interfaces`) and check them
with `python3 scripts/check_interfaces.py outcome.json`. See
[references/idd-practices.md](references/idd-practices.md).

### Stage 5: Define tests before implementation (TDD)

Translate acceptance criteria and interface contracts into executable
verification wherever practical.

Do not treat a criterion as ready when it has no verification method or
practical test. Name the gap and decide whether to ask, use a manual proof, or
record an explicit limitation before implementation.

Follow the Red-Green-Refactor cycle:

**RED**
- Write tests describing the expected behaviour.
- Include important edge cases and failure scenarios.
- Verify that the relevant new tests fail for the expected reason.

**GREEN**
- Implement the smallest solution that makes the tests pass.
- Avoid implementing unrelated functionality.
- Re-run relevant tests.

**REFACTOR**
- Improve code structure without changing verified behaviour.
- Remove duplication and unnecessary complexity.
- Re-run tests after refactoring.

Tests should cover the behaviour that matters, not merely exercise lines
of code.

Consider the appropriate test levels:

- Unit tests for isolated logic.
- Integration tests for interactions between components.
- Contract tests for API, CLI, event, and tool interfaces.
- End-to-end tests for important user journeys.
- Regression tests for previously working behaviour.
- Security and performance checks where relevant.

For bug fixes, first reproduce the defect with a test where practical.
Then implement the fix and verify that the regression test passes.

If the project does not have an established testing framework, do not
automatically introduce a large testing stack. Choose an appropriate
lightweight approach and explain any limitations.

Never:
- Delete a failing test simply to make the suite pass.
- Change expected results without establishing that the original
  expectation was incorrect.
- Reduce assertions to hide implementation defects.
- Mock away the behaviour that the test is supposed to verify.
- Modify production code solely to satisfy an incorrectly designed test.

Tests are part of the specification of expected behaviour.

Helper: `python3 scripts/check_acceptance.py outcome.json` confirms every
criterion has a verification method and supporting evidence. See
[references/tdd-practices.md](references/tdd-practices.md).

### Stage 6: Implement within the boundaries

Once the outcome, specification, interfaces, and relevant tests are
understood, implement the solution.

During implementation:

- Keep the original outcome visible.
- Work in small, understandable increments.
- Follow existing architectural and coding conventions.
- Respect the agreed interfaces.
- Prefer focused changes over broad rewrites.
- Avoid unrelated refactoring.
- Do not add speculative features.
- Preserve existing behaviour.
- Keep dependencies and abstractions proportionate.
- Trace and change the complete path from entry point to outcome across the
  owning layers.
- Reuse a fitting seam. Refactor only when a patch would duplicate behaviour,
  weaken ownership, or hide a root cause.
- Keep the system runnable and preserve existing invariants.
- Omit polish, modes, providers, extensibility, configuration, dependencies,
  services, migrations, and new surfaces unless acceptance or lifecycle
  (install, run, retire) requires them. State material tradeoffs.
- Stop once the acceptance criteria pass; do not add unrelated improvement.
- Run relevant tests as implementation progresses.

When a test fails, investigate the underlying cause.

Determine whether the failure is caused by:
- An implementation defect.
- An incorrect test.
- An incomplete or misunderstood requirement.
- An incorrect interface assumption.
- An environmental or dependency issue.

Fix the actual cause.

Do not assume that every failing test means the implementation is wrong,
but never dismiss failures without evidence.

If implementation reveals a genuine problem with the specification,
stop and reassess the requirement rather than silently changing it.

Helper: `python3 scripts/check_scope.py outcome.json` compares the diff
against the declared scope; re-run it during long sessions to catch drift.

### Stage 7: Verify the outcome (SDD + TDD + IDD)

Do not stop when the code compiles or the tests pass.

Evaluate the finished work against all three disciplines.

Exercise the implemented path end-to-end with focused proof tied to the
acceptance criteria. Stop when those criteria pass. Do not continue with
unrelated polish or speculative hardening.

**SDD — Specification verification**
- Does the implementation satisfy the original requirements?
- Are the design decisions and constraints respected?
- Is the intended problem actually solved?
- Has any existing functionality been unintentionally changed?

**TDD — Behaviour verification**
- Do the new tests pass?
- Do the relevant existing tests still pass?
- Are important edge cases covered?
- Are failure conditions handled correctly?
- Have regressions been introduced?

**IDD — Interface verification**
- Do interfaces match their agreed contracts?
- Are inputs and outputs correct?
- Are error responses and exit codes correct?
- Are integrations and user journeys functioning?
- Is compatibility maintained?

Run the appropriate project checks, which may include:

- Test suites.
- Type checking.
- Linting and formatting checks.
- Build and compilation.
- Schema validation.
- Contract tests.
- Integration and end-to-end tests.
- Security checks.
- Performance checks.

Choose checks according to the change's risk and impact.

Do not claim that a check passed if it was not actually executed.

If a check cannot be executed, clearly identify it as unverified.

Helpers, run before completion:

```bash
python3 scripts/check_tdd.py
python3 scripts/check_interfaces.py outcome.json
python3 scripts/check_scope.py outcome.json
python3 scripts/check_evidence.py outcome.json --evidence .odd/evidence.json
```

Record each command's real exit code and output as an evidence record; see
[references/verification-guidelines.md](references/verification-guidelines.md).

### Stage 8: Report evidence and completion

Provide a concise summary of the delivered outcome.

Include:

1. **Outcome:** What problem was solved?
2. **Implementation:** What changed and why?
3. **Specification:** What requirements or design decisions were addressed?
4. **Interfaces:** What contracts were introduced or preserved?
5. **Tests:** What tests were added or changed?
6. **Verification:** Which checks were executed and their results?
7. **Limitations and gaps:** What lacks evidence, what was missing upfront,
   and what remains unverified or incomplete?
8. **Follow-up:** Are there any known risks or outstanding decisions? What
   would trigger further work?

Report only material omissions and the specific trigger for follow-up work.

Be explicit about the difference between:
- Implemented.
- Tested.
- Verified.
- Assumed.
- Not verified.

A feature is not complete merely because the implementation task is finished.

It is complete when the agreed outcome has sufficient supporting evidence.

Helper: `python3 scripts/generate_report.py outcome.json --evidence
.odd/evidence.json --checks-dir .odd/checks --out verification-report.md`
produces the evidence trail and the definition-of-done gate. Use
[templates/verification-report.md](templates/verification-report.md).

## 4. Lightweight SDD practices

Use these practices to maintain useful specifications without creating
unnecessary process overhead.

### Keep specifications focused

A specification should help someone understand and verify the work.

It should not become a second implementation.

Prefer:
- Clear problem statements.
- Explicit requirements.
- Observable acceptance criteria.
- Important constraints.
- Relevant interface definitions.
- Significant design decisions.

Avoid:
- Repeating the entire task description in multiple documents.
- Excessive narrative.
- Documents that simply restate source code.
- Duplicated requirements across multiple files.
- Elaborate phase gates for small changes.
- Plans that require more maintenance than the feature itself.

### Use progressive detail

Not every change needs the same level of specification.

**Small changes**
- Short description of the intended outcome.
- Relevant acceptance criteria.
- Focused tests.
- Existing interfaces and conventions.

**Medium changes**
- Short specification.
- Design decisions and constraints.
- Interface definitions.
- Behaviour and regression tests.
- Verification checklist.

**Large or high-risk changes**
- More complete specification.
- Explicit architecture and integration decisions.
- Detailed interface contracts.
- Security, reliability, and failure considerations.
- Comprehensive test strategy.
- Migration and compatibility planning.
- Clear acceptance and release criteria.

Scale the documentation to the risk, not the agent's desire to produce
more documentation.

### Preserve important decisions

Record decisions that materially influence implementation or future work.

For significant decisions, capture:

- Decision.
- Reason.
- Alternatives considered where relevant.
- Consequences or trade-offs.

Do not record every trivial implementation choice.

Use existing architecture documentation or a lightweight decision record
where appropriate.

### Keep one source of truth

Avoid allowing the specification, task description, tests, and code to
drift apart.

The intended outcome and agreed acceptance criteria are authoritative.

Tests provide executable evidence of expected behaviour.

Interface definitions provide authoritative integration boundaries.

Implementation must satisfy all three.

When requirements change, update the relevant artefacts together.

## 5. Change control and agent accountability

The agent must not unilaterally redefine success.

The following are controlled changes:

- Removing or weakening acceptance criteria.
- Changing expected test behaviour.
- Changing public interfaces or schemas.
- Removing existing functionality.
- Changing architectural constraints.
- Expanding scope materially.
- Introducing breaking changes.

When one of these changes appears necessary:

1. Identify the conflict or limitation.
2. Explain why the original requirement cannot or should not be maintained.
3. Describe the impact of changing it.
4. Propose an alternative.
5. Seek approval when the change affects agreed requirements or contracts.
6. Update the relevant specification, tests, and interfaces after approval.

The agent may freely change internal implementation details when they
remain within the agreed boundaries.

This distinction is essential:

**The agent controls how it implements the solution. It does not control
what constitutes an acceptable solution.**

## 6. Handling ambiguity and unexpected discoveries

Development is iterative. New information may emerge during implementation.

When this happens:

- Do not blindly follow an outdated assumption.
- Do not silently redefine the desired outcome.
- Identify whether the discovery affects requirements, design, interfaces,
  tests, or implementation only.
- Update the relevant artefacts when necessary.
- Ask for clarification when a material decision requires human judgement.

For minor implementation discoveries, make a reasonable engineering
decision and continue.

For changes that affect user expectations, security, data integrity,
compatibility, cost, or system architecture, escalate appropriately.

Maintain traceability between the original outcome and any approved changes.

## 7. Anti-patterns to avoid

Never mistake process compliance for engineering quality.

Avoid the following:

| Anti-pattern | Expected behaviour |
|---|---|
| Coding immediately from a vague prompt | Establish the intended outcome first |
| Writing huge specifications for trivial work | Use proportional documentation |
| Treating generated plans as proof | Validate against acceptance criteria |
| Writing tests after implementation as the only validation | Define expected behaviour first |
| Testing only happy paths | Cover important failure and edge cases |
| Ignoring existing tests | Preserve and verify existing behaviour |
| Changing contracts to suit implementation | Protect agreed interfaces |
| Changing tests to make code pass | Investigate the actual failure |
| Large, unrelated refactors | Keep changes focused |
| Starting with a missing or vague outcome, contract, or verification method | Call out the gap before implementation |
| Over-polishing or speculative extensibility | Omit unless acceptance requires it |
| Local patch hiding a root cause | Change the owning layers along the end-to-end path |
| New surface, dependency, config, service, or migration without a need | Tie it to acceptance or lifecycle; state the tradeoff |
| Continuing after acceptance passes | Stop; report only material gaps and triggers |
| Claiming success because code compiles | Verify the delivered outcome |
| Reporting tests that were never run | Report evidence honestly |
| Declaring completion without checking requirements | Evaluate SDD, TDD, and IDD |

Do not introduce OpenSpec, Spec Kit, or another specification workflow
as a prerequisite for using this skill.

Use existing repository tooling and conventions. The methodology should
improve engineering outcomes, not create a new administrative burden.

## 8. Definition of done

Before declaring work complete, evaluate the following checklist.

### Outcome
- [ ] The original problem and intended outcome are understood.
- [ ] The solution addresses the actual problem.
- [ ] Acceptance criteria have been evaluated.
- [ ] Explicit non-goals are defined.
- [ ] Upfront gaps in outcome, spec, contract, or verification were called out.
- [ ] Scope has remained controlled.

### Specification (SDD)
- [ ] Relevant requirements and constraints are understood.
- [ ] Important design decisions are respected.
- [ ] Existing behaviour has been considered.
- [ ] Necessary documentation is accurate and up to date.

### Tests (TDD)
- [ ] Relevant expected behaviours have been defined in tests.
- [ ] Each criterion has a verification method or explicit limitation.
- [ ] New and relevant regression tests pass.
- [ ] Existing relevant tests pass.
- [ ] Important edge cases and failure scenarios are covered.
- [ ] No tests have been weakened or removed to manufacture success.

### Interfaces (IDD)
- [ ] Affected schemas and contracts were defined upfront or their absence stated.
- [ ] Agreed interfaces and schemas are respected.
- [ ] Inputs, outputs, and errors are verified.
- [ ] Relevant integrations and user journeys work.
- [ ] Compatibility requirements are maintained.

### Quality and verification
- [ ] Implementation follows project conventions.
- [ ] Changes are focused and proportionate.
- [ ] No polish, speculative extensibility, or unnecessary surface/dependency added.
- [ ] End-to-end path was exercised with focused proof; system stayed runnable.
- [ ] Stop condition reached: acceptance criteria passed.
- [ ] Relevant build, type, lint, and validation checks have been executed.
- [ ] Known limitations and unverified areas are documented.
- [ ] Completion is supported by evidence.

Not every checklist item requires a new artefact or automated test.
Apply the items relevant to the work and explicitly explain any exceptions.

## 9. Guiding principles

Keep these statements in mind throughout every development task:

1. Understand the outcome before implementing the solution.
2. Specify what success means before attempting to achieve it.
3. Define expected behaviour before writing implementation code.
4. Establish interface contracts before changing system boundaries.
5. Allow implementation freedom within agreed constraints.
6. Never change the definition of success simply to make work pass.
7. Prefer small, verifiable changes over large, speculative changes.
8. Validate the finished result against the original intent.
9. Be transparent about evidence, failures, and limitations.
10. Optimise for working software and reduced human intervention, not
    lines of code, completed tasks, or documentation volume.
11. Call out gaps in the outcome, specification, contract, or verification
    before implementing.
12. Stop when acceptance passes; report only material omissions and triggers.

## 10. The ultimate rule

**Do not optimise for completing the coding task. Optimise for delivering
the outcome the coding task was intended to achieve.**

A successful agent does not simply produce code that passes tests.

It produces software that:
- Solves the intended problem.
- Behaves as expected.
- Respects its interfaces.
- Fits into the existing system.
- Preserves required functionality.
- Adds no speculative scope or polish.
- Can be verified through meaningful evidence.

That is Outcome-Driven Development.

## 11. Verification helpers (guardrails)

The scripts in `scripts/` are optional, composable checks. They are not a
framework. They require no third-party Python packages, work with almost
any repository, and are usable independently in CI or pre-merge checks.

**Design principle:** do not automate the agent's thinking. Automate the
checks that catch it when its implementation drifts away from the intended
outcome. A checker exposes gaps; it never grants approval, rewrites tests,
or edits the specification.

| Script | Purpose | Stage |
|---|---|---|
| `validate_spec.py` | Required sections present, stable criterion IDs, no blank-vague placeholders | 1 / 3 |
| `check_acceptance.py` | Every criterion has a verification method and evidence | 5 / 7 |
| `check_interfaces.py` | Declared contracts found; optional drift comparison using repo tooling | 4 / 7 |
| `check_tdd.py` | Heuristic warning scan for missing tests, weakened assertions, test-only fixes | 7 |
| `check_scope.py` | Diff compared with declared scope, dependencies, deletions, destructive edits | 6 / 7 |
| `check_evidence.py` | Claims backed by real execution records, never by prose assertions | 7 / 8 |
| `generate_report.py` | Traceability report and definition-of-done gate | 8 |

Run the workflow:

```bash
# Before implementation
python3 scripts/validate_spec.py outcome.json

# During implementation
python3 scripts/check_acceptance.py outcome.json

# Before completion
python3 scripts/check_tdd.py
python3 scripts/check_interfaces.py outcome.json
python3 scripts/check_scope.py outcome.json
python3 scripts/check_evidence.py outcome.json --evidence .odd/evidence.json

# Final report
python3 scripts/generate_report.py outcome.json \
  --evidence .odd/evidence.json --checks-dir .odd/checks \
  --out verification-report.md
```

### Exit codes and output

Every script writes JSON to stdout and human-readable diagnostics to
stderr. Use `--human` for human-only output. Exit codes are identical
across all scripts:

| Code | Meaning |
|---|---|
| `0` | PASS — no findings |
| `1` | WARN — heuristic or incomplete; must be reviewed, never treated as success |
| `2` | FAIL — required condition unmet |
| `3` | ERROR — bad input or check could not run (not a pass) |

WARN and FAIL are never silently converted into success. Save each script's
JSON (`> .odd/checks/<name>.json`) so the reporter can aggregate it.

### Evidence rules

An evidence record is a structured execution artifact: a non-empty
`command` plus an integer `exit_code`. Prose such as "tests passed",
a bare boolean, or an agent-written statement is **never** evidence.
Use [templates/verification-report.md](templates/verification-report.md)
and [references/verification-guidelines.md](references/verification-guidelines.md).

### Authorization and safety

- Never execute a command from a specification automatically. Commands in
  `outcome.json` are inert unless the agent/user passes the explicit
  `--allow-commands` flag to `check_interfaces.py`.
- Delegate tests, lint, build, and schema validation to existing project
  tooling. These helpers do not install tools or invent test runners.
- Never modify tests or specifications to make a check pass.
- Git-aware where available, graceful where absent.
- Heuristic checks (TDD, scope) produce warnings only. Git history cannot
  prove that tests were written first. No static checker can prove intent,
  understanding, or user value. Those need engineering judgement and,
  sometimes, human acceptance.

### Drift review

On long-running work, re-read the original objective and ask:

- Are we still solving the original problem?
- Have we introduced work that does not contribute to the outcome?
- Have requirements silently changed?
- Are we optimising implementation details instead of user value?

Answer these explicitly in the final report. The helpers surface evidence
gaps; they cannot answer these questions for you.

### Worked examples

- [examples/feature-example.md](examples/feature-example.md) — feature work
  with acceptance criteria, contract checks, and evidence records.
- [examples/bugfix-example.md](examples/bugfix-example.md) — defect
  reproduction, regression test, and evidence-backed fix.
