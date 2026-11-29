# RAID register — <organisation / scope>

**Purpose.** Maintain an intelligent, interconnected operational register of risks, assumptions, issues and dependencies. Every material entry connects to ownership, governance implications, action, evidence and closure.

**Version:** <n> · **Date:** <date> · **Mode:** Analyst / Manager / Governance Advisor

## RAID entries

| ID | Type | Title | Statement | Status | Impact | Likelihood | Tier | Material | Accountable (A) | Action owner (R) | Source | Label | Governance implication | Linked IDs | Due | Closure evidence |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `RSK-n` / `ASM-n` / `ISS-n` / `DEP-n` | risk / assumption / issue / dependency | <short title> | <what is known or relied on> | open / monitoring / accepted / invalidated / closed | 1–5 | 1–5 | L / S / E / C | yes / no | <named human> | <named human> | <document or observation> | Verified / Reported / Assumed | <governance response> | `OBJ-n`, `REQ-n`, `CTL-n`, `ACT-n`, `DEC-n`, `EVD-n` | <date> | `EVD-n` |

Example row for structure only:

| ID | Type | Title | Statement | Status | Impact | Likelihood | Tier | Material | Accountable (A) | Action owner (R) | Source | Label | Governance implication | Linked IDs | Due | Closure evidence |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `DEP-1` | dependency | Supplier API access | API access is required before integration testing | open | 4 | 4 | E | yes | <named human> | <named human> | Steering minutes 2026-11-20 | Reported | Review supplier boundary and contingency; escalate to sponsor | `OBJ-2`, `CTL-4`, `ACT-3`, `DEC-2` | 2026-12-01 | — |

## Relationships

| ID | From | To | Kind | Rationale | Label | Governance action |
|---|---|---|---|---|---|---|
| `RL-n` | `RAID ID` | `RAID ID` | contributes_to / increases_likelihood / invalidates / requires_escalation / requires_decision / related_to | <why the link exists> | Verified / Reported / Assumed | <action, decision or control review> |

Example chain for structure only:

| ID | From | To | Kind | Rationale | Label | Governance action |
|---|---|---|---|---|---|---|
| `RL-1` | `DEP-1` | `ISS-1` | contributes_to | API access was outstanding when testing was delayed | Reported | Assign action owner; review supplier contingency |
| `RL-2` | `ISS-1` | `RSK-1` | increases_likelihood | Delay reduces time available for supplier delivery | Reported | Re-score risk; test control adequacy |
| `RL-3` | `RSK-1` | `ASM-1` | invalidates | Delivery assumption no longer holds | Assumed | Reopen sponsor decision `DEC-2` |

## Actions

| ID | Action | RAID item | Owner (R) | Due | Status | Evidence | Acceptance test |
|---|---|---|---|---|---|---|---|
| `ACT-n` | <specific action> | `RAID ID` | <named human> | <date> | open / in progress / done / closed | `EVD-n` | <how completion is verified> |

## Decisions

| ID | Decision required | Trigger item | Decider (A) | Status | Authority | Evidence |
|---|---|---|---|---|---|---|
| `DEC-n` | <decision> | `RAID ID` | <named human> | open / made / closed | <delegated authority reference> | `EVD-n` |

## Governance implication register

| RAID ID | Material? | Governance response | Control / decision / action | Escalation authority | Human decision required? | Evidence |
|---|---|---|---|---|---|---|
| `RAID ID` | yes / no | Review control adequacy / reassess decision / escalate / contingency / authorised acceptance / evidence-based closure | `CTL-n`, `DEC-n`, `ACT-n` | <named human or forum with named owner> | yes / no | `EVD-n` |

**Rule:** no material entry without a governance implication; no escalation without a named authority; no decision assigned to an agent.

## Closure protocol

| Check | Requirement | Result |
|---|---|---|
| Closure evidence exists | `EVD-n` recorded and retrievable | <yes / gap IDs> |
| Control effectiveness checked | Re-test recorded where the entry affected a control | <yes / gap IDs> |
| Human sign-off recorded | Named human accepted closure | <yes / gap IDs> |
| Relationships reviewed | Linked entries re-scored or explained | <yes / gap IDs> |
| Status changed only after evidence | No status-only closure | <yes / gaps> |

## Integrity checks

| Check | Result |
|---|---|
| Every ID is unique and matches its type prefix | <yes / gaps> |
| Every material entry has impact, likelihood, tier and rationale | <yes / gaps> |
| Every material entry has one accountable human | <yes / gaps> |
| Every material entry has a governance implication | <yes / gaps> |
| Every relationship has a rationale and evidence label | <yes / gaps> |
| Every closed entry has closure evidence | <yes / gaps> |
| Every overdue action is escalated or re-baselined by a human | <yes / gaps> |
| Suppliers, committees, departments, management and agents are never Accountable | <yes / exceptions> |
| RAID is described as operational, not enterprise risk management | <yes / exceptions> |

## Open items

| ID | Open issue | Consequence | Resolve with | Due |
|---|---|---|---|---|
