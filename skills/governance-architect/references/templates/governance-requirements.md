# Governance requirements — <organisation / scope>

**Purpose.** State testable architectural requirements derived from objectives, risks and obligations. Vague requirements are not governance; rewrite them with subject, condition, outcome and scope.

**Version:** <n> · **Date:** <date>

## Requirements

| REQ ID | Requirement statement | Objective (OBJ ID) | Source / obligation | Framework reference | Risk | Tier | Proposed control (CTL ID) | Owner (A) | Acceptance criteria | Status | Label |
|---|---|---|---|---|---|---|---|---|---|---|---|

Example row for structure only:

| REQ ID | Requirement statement | Objective (OBJ ID) | Source / obligation | Framework reference | Risk | Tier | Proposed control (CTL ID) | Owner (A) | Acceptance criteria | Status | Label |
|---|---|---|---|---|---|---|---|---|---|---|---|
| REQ-1 | Before any supplier account gains production access, the organisation's system owner must approve the requested scope in the access workflow | OBJ-1 | Internal access policy; supplier risk assessment | ISO 27001 A.5.15 / A.8.2 (reference only) | Unauthorised supplier change | E | CTL-1 | <named human> | Approval record exists before account activation; no unapproved production access in sample | Proposed | Reported |

Status: Proposed · Approved · Implemented · Verified · Retired.

Framework references are references only. Their presence does not establish compliance.

## Normalisation rules

| Vague source | Testable rewrite |
|---|---|
| "Changes must be appropriately authorised" | "Before a production change is executed, a named approver with authority for the change tier must record approval in the change system." |
| "Access should be reviewed regularly" | "Supplier production access is reviewed quarterly by the system owner; unreviewed accounts are disabled within 5 business days." |
| "Suppliers must manage risk" | "Supplier must provide its risk assessment and remediation evidence within 10 business days of request; internal owner reviews and records acceptance." |

## Orphan check

| Check | Result |
|---|---|
| Every requirement has an objective | <yes / gaps> |
| Every requirement has a tier and rationale | <yes / gaps> |
| Every material requirement has a linked control | <yes / gaps> |
| Every requirement has named ownership | <yes / gaps> |
| Every requirement has acceptance criteria | <yes / gaps> |
| No vague terms remain unquantified | <yes / list> |

## Open items

| ID | Requirement needing human decision | Impact | Resolve with | Due |
|---|---|---|---|---|
