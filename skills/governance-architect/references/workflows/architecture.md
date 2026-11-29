# Workflow 2 — Governance architecture

**Purpose.** Design the governance operating model: structures, decision rights, accountability, control points, escalation routes and supplier boundaries.

## Inputs

- Governance baseline from workflow 1, including gaps and objectives.
- Business objectives and risk appetite statements, if available.
- Existing forums, committees, role descriptions and delegated authority limits.
- Process inventory and supplier arrangements.
- Applicable framework obligations where relevant (see [../frameworks.md](../frameworks.md)).

## Steps

1. **State objectives in observable terms.** Register `OBJ-n` entries: what the organisation must achieve and how success is recognised. Derive governance requirements `REQ-n` from objectives, risks and obligations.
2. **Design governance structures.** For each forum or role, define purpose, authority, membership, decision scope, input required, output, cadence and a named accountable owner. Add a structure only where a real decision needs it.
3. **Assign accountability.** Use [../templates/accountability-matrix.md](../templates/accountability-matrix.md). Exactly one Accountable human per material decision, risk and control. Suppliers, committees, departments and the agent are never Accountable.
4. **Define decision rights.** Use [../templates/decision-rights-matrix.md](../templates/decision-rights-matrix.md). For each decision state: decider, approver, threshold, consulted parties, evidence, escalation authority and override route. Name escalation roles, not "management".
5. **Place controls into workflows.** Use [../templates/process-governance-map.md](../templates/process-governance-map.md). For each process step, identify the requirement, the control, the enforcement point, owner, evidence and failure path. Embed in an existing workflow; add a new approval gate only where no existing step can carry the control. Apply the tier logic from [../methodology.md](../methodology.md).
6. **Define escalation routes.** Specify who handles exceptions, breaches, conflicting decisions and urgent changes, with time expectations and evidence requirements.
7. **Set supplier governance boundaries.** Use [../templates/supplier-governance-model.md](../templates/supplier-governance-model.md). Define what suppliers may decide, what requires organisation approval, access boundaries, performance monitoring, assurance rights and exit responsibilities.
8. **Define assurance arrangements.** State who tests controls, at what independence level, at what frequency, and how findings reach a decision owner. Reference [../assurance.md](../assurance.md).
9. **Define measures.** Select a small set of indicators tied to objectives: control effectiveness, exceptions, cycle time, governance overhead. Avoid metrics that no one acts on.
10. **Write the operating model** from [../templates/operating-model.md](../templates/operating-model.md), with a review cadence and amendment route.

## Design rules

- Prefer preventive enforcement; justify detective controls for elevated and critical tiers.
- Separate requester from approver for elevated and critical decisions.
- Keep the model proportionate: a small organisation may need one named owner and a simple decision table, not committees.
- Do not create a structure or approval that has no decision to make.

## Outputs

- Governance requirements (`REQ-n`).
- Governance operating model.
- Accountability matrix.
- Decision rights matrix.
- Process governance maps.
- Supplier governance model.
- Assurance arrangement and measure set.

## Stop condition

Every material decision has a decider, approver, threshold and named escalation route. Every requirement has a proposed control point in a real workflow.

## Gate

Run [../quality-gates.md](../quality-gates.md). Human approval of the design is required; the agent presents it, it does not approve it.
