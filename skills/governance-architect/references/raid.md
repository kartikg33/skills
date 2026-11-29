# RAID management and intelligence

RAID is the operational register of **Risks, Assumptions, Issues and Dependencies**. In Governance Architect it is not a side spreadsheet. It is a mechanism for making governance visible and actionable in day-to-day work.

RAID entries connect to the rest of the architecture:

**Governance operating model** → accountability · decision rights · controls · assurance

**RAID management engine** → risk · assumption · issue · dependency

**Governance action and assurance** → ownership · escalation · decisions · controls · evidence · closure

Every material RAID entry must be assessed for governance implications. An entry is not "managed" because its status changed. It is managed when ownership, action, decision, control, evidence and closure are traceable.

## Scope boundary

| Layer | Scope | Not to conflate with |
|---|---|---|
| RAID | Operational register of risks, assumptions, issues and dependencies across projects, programmes, operations and transformation | enterprise risk management |
| Risk management | Wider process of identifying, assessing, treating, monitoring and accepting risk | A single RAID register |
| Governance | Accountability, decision-making, control, evidence and oversight arrangements for both | A risk function or a spreadsheet |

RAID connects these layers. It does not replace them. Material risk acceptance and design approval remain human decisions. See [methodology.md](methodology.md) and [quality-gates.md](quality-gates.md).

## Taxonomy

| Type | ID | Question | Classification test | Common failure mode |
|---|---|---|---|---|
| Risk | `RSK-n` | What could happen? | Future, uncertain event with consequence | Recorded as an issue once concern grows; no owner |
| Assumption | `ASM-n` | What are we relying on? | Belief used in planning or a decision; may be invalidated | Buried in a plan; never tested |
| Issue | `ISS-n` | What has happened? | Present problem or deviation requiring response | Vague description; no action owner or due date |
| Dependency | `DEP-n` | What do we rely on? | External person, team, supplier, system, access or decision needed for progress | Logged once; not monitored |
| Relationship | `RL-n` | How do entries affect each other? | Explicit, evidenced causal or dependency link between two entries | Four isolated records hiding one exposure |

Classify by **what is known**, not by perceived severity. An uncertain supplier delay is a risk. A missed supplier milestone is an issue. "Supplier will provide resources next month" is an assumption until confirmed. "API access required before testing" is a dependency.

## RAID capabilities

| Capability | What the agent does |
|---|---|
| Capture | Extract RAID items from documents, meetings and conversations |
| Classification | Distinguish risks, assumptions, issues and dependencies |
| Challenge | Identify vague, duplicated or incorrectly classified entries |
| Assessment | Assess impact, likelihood, urgency and materiality |
| Ownership | Identify accountable owners and action owners |
| Traceability | Link entries to controls, objectives, projects, decisions and actions |
| Escalation | Identify when governance intervention is needed |
| Monitoring | Track changes, overdue actions and emerging exposure |
| Closure | Validate closure evidence rather than simply changing status |
| Reporting | Produce meaningful governance reports and dashboards |

## Assessment

Use impact and likelihood from 1 to 5. Record the reason and evidence label for each score. Do not invent precision.

| Field | Rule |
|---|---|
| Impact | 1 negligible · 2 minor · 3 material · 4 major · 5 severe |
| Likelihood | 1 remote · 2 unlikely · 3 possible · 4 likely · 5 near certain |
| Urgency | Derived from time-to-effect and current exposure: Low · Medium · High · Critical |
| Tier | Use `methodology.md` tiers: `L`, `S`, `E`, `C`; record rationale |
| Material | `true` when the entry could change an objective, decision, control, supplier boundary or assurance conclusion |

Raise the tier where the entry involves supplier production access, privileged access, a control change, a regulatory obligation, prior control failure or concentration of authority.

## Relationship-based RAID intelligence

A conventional log stores each entry separately. Governance Architect maps relationships and derives governance action from them.

Example pattern:

- Risk: supplier may not deliver the integration on time.
- Issue: integration testing has already been delayed.
- Dependency: supplier API access is still outstanding.
- Assumption: supplier will provide technical resources next month.

The connected reading is:

- Dependency `contributes_to` issue: missing API access helps explain the delay.
- Issue `increases_likelihood` of risk: the delay makes late delivery more probable.
- Risk or dependency `invalidates` assumption: the resource promise may no longer hold.
- Exposure `requires_escalation`: supplier boundary or performance needs challenge.
- Exposure `requires_decision`: sponsor may need to decide on scope, date or supplier action.

This is relationship-based RAID management, not record keeping.

### Relationship types

| Kind | Meaning | Typical direction | Governance response |
|---|---|---|---|
| `contributes_to` | Cause or enabling condition | Dependency → Issue; Issue → Issue | Assign action owner; review control at source |
| `increases_likelihood` | Raises probability of a risk | Issue / Dependency → Risk | Re-score risk; test control adequacy |
| `invalidates` | Undermines an assumption or decision basis | Issue / Risk → Assumption | Reopen decision; record human decision |
| `requires_escalation` | Needs authority beyond current owner | Any → Any | Name escalation authority and deadline |
| `requires_decision` | Human decision needed before progress | Any → Any | Open `DEC-n`; name decider and evidence |
| `related_to` | Non-causal association | Any → Any | Keep visible; do not infer causation |

A relationship requires a rationale and evidence label. `related_to` never becomes a causal claim.

## Governance implications

**Rule:** every material RAID entry is assessed for governance implications before it is treated as managed.

| RAID event | Governance response |
|---|---|
| High risk identified | Review risk appetite and control adequacy |
| Assumption invalidated | Reassess decisions based on that assumption |
| Critical issue raised | Trigger escalation and corrective action |
| Dependency threatened | Review accountability and contingency arrangements |
| Risk accepted | Record authorised risk acceptance |
| Issue closed | Validate evidence and control effectiveness |

Record the result in the RAID register. Link to `CTL-n`, `REQ-n`, `DEC-n`, `ACT-n` and `EVD-n` where relevant. No link, no implied governance response.

## Operating modes

| Mode | Purpose | Allowed actions | Stop condition |
|---|---|---|---|
| RAID Analyst | Review existing logs | Challenge classification, find duplicates, map relationships, identify emerging exposure | Stop before changing the system of record without approval |
| RAID Manager | Capture and maintain entries | Add, update, track and report items; maintain links and evidence | Stop before accepting material risk or approving closure without evidence |
| RAID Governance Advisor | Connect RAID to governance | Challenge ownership, trigger escalation, open decision items, link to controls and assurance | Stop before making the decision or certifying effectiveness on behalf of management |

Use the narrowest mode that satisfies the request. Mode is not permission to bypass human accountability.

## Interconnected data model

The system of record is a structured dataset, not a flat spreadsheet. Spreadsheets are an import/export view.

Stable IDs:

| Prefix | Entity |
|---|---|
| `RSK-n` | Risk |
| `ASM-n` | Assumption |
| `ISS-n` | Issue |
| `DEP-n` | Dependency |
| `RL-n` | Relationship |
| `ACT-n` | Action |
| `DEC-n` | Decision |

Each entry carries: `id`, `type`, `title`, `statement`, `status`, `tier`, `impact`, `likelihood`, `material`, `accountable_owner`, `action_owner`, `source`, `label`, optional `due`, optional `closure_evidence`, links to objectives, requirements, controls, decisions and actions, and `governance_implication`.

Each relationship carries: `id`, `from`, `to`, `kind`, `rationale`, `label`.

Use [templates/raid-register.md](templates/raid-register.md) for human-readable artefacts and [templates/raid-governance-report.md](templates/raid-governance-report.md) for reporting. Use `scripts/raid.py` to validate, analyse, report and convert the JSON dataset. CSV exchange uses `entries.csv`, `relationships.csv`, `actions.csv` and `decisions.csv`; relationships are never discarded during export.

## Gate

Run [workflows/raid-management.md](workflows/raid-management.md) and [quality-gates.md](quality-gates.md). Do not present a RAID artefact with unlabelled claims, unnamed accountable owners, unsupported closure, or material entries without governance implications.
