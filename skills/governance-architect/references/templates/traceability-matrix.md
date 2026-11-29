# Governance traceability matrix — <organisation / scope>

**Purpose.** Link business objective → governance requirement → architectural control → operational evidence → assurance → improvement. This is the mandatory artefact for any engagement producing controls. It stops governance becoming disconnected documents.

**Version:** <n> · **Date:** <date>

## Matrix

| OBJ ID | Business objective | REQ ID | Governance requirement | CTL ID | Architectural control (enforcement point) | EVD ID | Operational evidence (source) | ASR ID | Assurance (method, frequency, tester) | IMP ID | Improvement / finding | Owner (A) | Status | Label |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

## Link integrity check

| Check | Result |
|---|---|
| Every objective has at least one requirement | <yes / gaps> |
| Every material requirement has at least one control | <yes / orphan REQ IDs> |
| Every control has an enforcement point in a real workflow | <yes / gaps> |
| Every control has at least one evidence item | <yes / orphan CTL IDs> |
| Every evidence item has a test | <yes / orphan EVD IDs> |
| Every test has a tester, method, frequency and independence level | <yes / gaps> |
| Every finding has an improvement item and named owner | <yes / gaps> |
| Every retired control has a decision record and owner acceptance | <yes / gaps> |
| Framework references recorded as references, not compliance claims | <yes / exceptions> |

## Break register

| ID | Broken link | Consequence | Owner | Action | Due |
|---|---|---|---|---|---|

## Status definitions

| Field | Values |
|---|---|
| Control status | Documented · Implemented · Evidenced · Tested · Effective |
| Assurance result | Not tested · Pass · Fail · Insufficient evidence · Not testable |
| Improvement status | Proposed · Accepted · In progress · Closed |

**Rule:** no requirement without a control; no control without evidence; no evidence without a test; no test without an improvement route.
