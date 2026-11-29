# Decision rights matrix — <organisation / scope>

**Purpose.** State who can decide, approve and escalate for each material decision, with thresholds and recorded evidence. "Escalate to management" is not a route; name the role.

**Version:** <n> · **Date:** <date>

## Matrix

| ID | Decision | Decider | Approver | Threshold / condition | Consulted | Evidence recorded | Escalation authority | Override route | Tier | Label |
|---|---|---|---|---|---|---|---|---|---|---|

Example row for structure only:

| ID | Decision | Decider | Approver | Threshold / condition | Consulted | Evidence recorded | Escalation authority | Override route | Tier | Label |
|---|---|---|---|---|---|---|---|---|---|---|
| DR-1 | Grant supplier production access | System owner | CISO | Any production access; new or changed scope | Security, service owner | Access ticket + approval record | CIO | CISO + risk acceptance by CIO, recorded | E | Reported |

## Threshold rules

| Tier | Approval requirement | Separation of duties |
|---|---|---|
| L | No separate approval; bounded authority | Not required |
| S | One named approver | Recommended |
| E | Named approver plus second-line oversight | Requester ≠ approver |
| C | Two named human approvers; escalation route | Requester ≠ approver, mandatory |

## Escalation routes

| Situation | Trigger | Escalates to | Time expectation | Record required |
|---|---|---|---|---|

## Governance decision test

| Check | Result |
|---|---|
| Decider and approver are named humans | <yes / gaps> |
| Threshold is objective and testable | <yes / gaps> |
| Escalation authority is named | <yes / gaps> |
| Evidence is generated before or at the decision | <yes / gaps> |
| Override requires recorded risk acceptance by a named human | <yes / gaps> |
| Requester and approver separated for Tier E and C | <yes / gaps> |

## Open items

| ID | Unresolved decision right | Impact | Resolve with | Due |
|---|---|---|---|---|
