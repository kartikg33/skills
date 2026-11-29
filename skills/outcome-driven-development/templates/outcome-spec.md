# Outcome specification: <name>

<!--
Copyright 2026 Kartik Gohil
SPDX-License-Identifier: Apache-2.0

Copy this file for work that needs a written specification. Keep it short.
The machine-readable companion is outcome.json; keep both in sync.
-->

Change type: feature | bugfix | refactor | architecture
Date: <YYYY-MM-DD>

## Objective

<!-- One or two sentences. What observable outcome changes for the user or system? -->

## Context

<!-- Why now? What existing behaviour is relevant? What problem is actually being solved? -->

## Requirements

- R1: <observable requirement>
- R2: <observable requirement>

## Scope

In scope:

- `path/to/module/**`
- `tests/**`

Out of scope:

- `docs/legacy/**`
- dependency upgrades

Non-goals:

- <what this work deliberately will not attempt>

## Constraints

- No breaking API changes.
- No new external dependencies.
- Existing behaviour of X must be preserved.

## Design decisions

See `decision-record.md` for significant decisions. Summary:

- <decision and short reason>
- <new surface/dependency/service/config/migration, if any, and its acceptance or lifecycle reason>

## Interfaces

| Interface | Type | Contract artifact | Compatibility rule |
|---|---|---|---|
| GET /customers/{id} | REST | `openapi.yaml` | additive only |
| CustomerCache.get | public API | `src/cache.py` | signature stable |

## Open gaps

<!-- Missing or vague outcome, acceptance criterion, contract/schema, or verification method. State impact and whether implementation is blocked. -->

- <none | gap, impact, blocked?>

## Acceptance criteria

- AC-001: Repeated requests for unchanged customer data avoid database queries.
  Verification: integration-test — `tests/integration/test_customer_cache.py`
- AC-002: Updated customer data invalidates stale cache entries.
  Verification: integration-test — `tests/integration/test_customer_cache.py`
- AC-003: The API response schema remains compatible.
  Verification: contract-test — `tests/contracts/test_customer_api.py`

Write criteria as observable results, not implementation steps. Give each one a
stable `AC-<number>` id and a verification method.

## Verification approach

- Tests: <project test command>
- Interface checks: <project contract/schema command or "hash baseline">
- Build and lint: <project commands>
- Manual checks: <what a human must confirm, and who>

Stop condition: all `AC-<number>` verification methods pass.

Record every executed command and exit code in `.odd/evidence.json`.

## Controlled changes

Changes to acceptance criteria, tests, public interfaces, constraints, or scope
require approval. Record them here with a reason and the approver:

- <none | change, reason, approver>

## Limitations

- <what will remain unverified and why>
