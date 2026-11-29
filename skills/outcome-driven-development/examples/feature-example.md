# Example: customer caching feature

Request: "Cache customer lookups so we stop hitting the database so much."

The outcome is not "add caching". The outcome is fewer redundant database
queries with no stale data and no broken contract.

## 1. Outcome specification

`outcome.json`:

```json
{
  "name": "Customer caching",
  "change_type": "feature",
  "objective": "Reduce unnecessary database queries for customer retrieval without returning stale data or changing the API contract.",
  "scope": {
    "in": ["src/customers/**", "tests/integration/**", "tests/contracts/**"],
    "out": ["docs/legacy/**", "requirements.txt", "package.json"]
  },
  "constraints": [
    "No breaking API changes",
    "No additional external dependencies"
  ],
  "verification": {
    "approach": "Integration tests for cache reuse and invalidation; contract test against the OpenAPI baseline; existing suite and lint must stay green."
  },
  "interfaces": [
    {
      "name": "GET /customers/{id}",
      "type": "rest",
      "path": "openapi.yaml",
      "compatibility": "additive-only"
    }
  ],
  "acceptance_criteria": [
    {
      "id": "AC-001",
      "description": "Repeated requests for unchanged customer data reuse cached data instead of a second database query.",
      "verification": "integration-test",
      "test": "tests/integration/test_customer_cache.py",
      "required": true
    },
    {
      "id": "AC-002",
      "description": "Updating a customer invalidates stale cache entries before the next read.",
      "verification": "integration-test",
      "test": "tests/integration/test_customer_cache.py",
      "required": true
    },
    {
      "id": "AC-003",
      "description": "The GET /customers/{id} response schema remains compatible with the published OpenAPI contract.",
      "verification": "contract-test",
      "test": "tests/contracts/test_customer_api.py",
      "required": true
    }
  ],
  "drift_review": {
    "1": "Yes — still reducing redundant customer queries.",
    "2": "No unrelated work; cache library already in the project.",
    "3": "No requirement changed; no approval needed.",
    "4": "Focus stayed on query reduction, not micro-optimising the cache key format."
  }
}
```

Run before writing code:

```bash
python3 scripts/validate_spec.py outcome.json
# PASS: required intent sections present
```

## 2. Tests before implementation

Write `tests/integration/test_customer_cache.py` with two tests: one asserting
the repository query counter does not increase on a repeated read, and one
asserting an update is visible on the next read. Watch both fail for the right
reason. Write `tests/contracts/test_customer_api.py` against `openapi.yaml`.

`check_acceptance.py` now finds a verification method for each criterion but
warns that evidence is not yet recorded — expected at this stage.

## 3. Implementation and scope guard

Implement the smallest cache in `src/customers/cache.py`. During implementation:

```bash
python3 scripts/check_scope.py outcome.json
python3 scripts/check_tdd.py --outcome outcome.json
```

Neither is proof. They catch an accidental edit to `requirements.txt` or a
cache implementation with no test reference.

## 4. Evidence

Run project tooling and record real results in `.odd/evidence.json`:

```json
{
  "claims": [
    {"claim": "tests pass", "kind": "tests", "ac_ids": ["AC-001", "AC-002"]},
    {"claim": "API is compatible", "kind": "contract", "ac_ids": ["AC-003"]},
    {"claim": "no regressions", "kind": "regression-suite"}
  ],
  "runs": [
    {
      "id": "RUN-001",
      "command": "python3 -m pytest -q tests/integration/test_customer_cache.py",
      "exit_code": 0,
      "output_file": "artifacts/cache-tests.txt",
      "output_sha256": "9f2c...",
      "ac_ids": ["AC-001", "AC-002"],
      "recorded_by": "ci"
    },
    {
      "id": "RUN-002",
      "command": "python3 -m pytest -q tests/contracts/test_customer_api.py",
      "exit_code": 0,
      "ac_ids": ["AC-003"],
      "recorded_by": "ci"
    },
    {
      "id": "RUN-003",
      "command": "python3 -m pytest -q",
      "exit_code": 0,
      "ac_ids": [],
      "recorded_by": "ci"
    }
  ]
}
```

The statement "tests pass" in `claims` is not evidence. `RUN-001` to `RUN-003`
are evidence because they carry commands and integer exit codes.

## 5. Verification and report

```bash
python3 scripts/check_evidence.py outcome.json --evidence .odd/evidence.json
python3 scripts/generate_report.py outcome.json \
  --evidence .odd/evidence.json --checks-dir .odd/checks \
  --out verification-report.md
```

The report shows three criteria with status `verified`, the claim table kept
separate from the execution-record table, and a PASS gate only if every required
check also passed. A warning in `check_scope.py` would produce WARN, not PASS.

## What this example demonstrates

- Objective and criteria recorded before code.
- Stable IDs link outcome to tests to evidence.
- Interfaces declared and checked against a baseline.
- Scope bounded to three path patterns.
- Claims never mistaken for execution records.
- Gate derived from evidence, not from confidence.
