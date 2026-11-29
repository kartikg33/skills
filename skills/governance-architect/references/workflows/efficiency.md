# Workflow 7 — Governance efficiency

**Purpose.** Make governance leaner, not heavier. Identify duplication, unnecessary handoffs, repetitive reporting and approval bottlenecks, and redesign without reducing meaningful risk or assurance independence.

## Inputs

- Control catalogue, process maps, decision rights matrix, assurance plan.
- Evidence requests, approval logs, meeting and reporting calendars.
- Cycle-time and effort data where available.
- Incident and exception history.

## Steps

1. **Inventory governance activity.** List every approval, check, review, report, evidence request, meeting and sign-off tied to each material process. Include informal steps found in discovery.
2. **Link each activity to a requirement and risk.** Use the traceability matrix. Activities with no link are immediate waste candidates.
3. **Record symptoms.** Apply the waste patterns in [../efficiency.md](../efficiency.md): duplicated checks, approval bottlenecks, handoffs, repetitive reporting, manual evidence collection, review of reviews, shadow registers, waiting time, blanket thresholds, controls over removed risks, evidence without a decision.
4. **Baseline overhead.** Record control count, approval steps, person-hours, cycle time with wait time separated, evidence requests per review, and share of system-generated evidence. Mark missing metrics as gaps.
5. **Apply reduction tests in order** from [../efficiency.md](../efficiency.md): risk-link, deletion, single-source, point-of-work, automation, threshold, consolidation, owner. Record the outcome for each candidate.
6. **Design lighter controls.** Where a control can be enforced earlier or automatically, specify the replacement using the control specification format. Keep one accountable human and the same requirement coverage.
7. **Protect independence.** Do not merge first-line operations with third-line assurance. Do not remove a control solely to save cost.
8. **Seek owner acceptance.** Every removal or weakening requires a named risk owner to accept residual risk. Record the decision and rationale; the agent does not accept risk.
9. **Update artefacts.** Revise control catalogue, process maps, evidence register, traceability matrix and assurance plan. Retire zombie controls explicitly with an effective date.
10. **Plan re-measurement.** Set a date to re-run the overhead metrics and re-test affected controls. Add `IMP-n` entries to the improvement roadmap.

## Outputs

- Waste register with symptom, linked risk and reduction-test outcome.
- Overhead baseline and target.
- Redesign proposals with replacement controls.
- Owner acceptance records for residual risk.
- Updated artefacts and re-test schedule.

## Stop condition

Every waste candidate has a decision: retain with rationale, redesign with replacement control, or retire with named owner acceptance. Overhead baseline recorded.

## Gate

Run [../quality-gates.md](../quality-gates.md). No accountability removed; no assurance independence merged; no requirement left without a control.
