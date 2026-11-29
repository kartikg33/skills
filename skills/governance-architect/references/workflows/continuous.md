# Workflow 6 — Continuous governance

**Purpose.** Keep governance relevant as the organisation changes. Assess governance implications of change, re-test affected controls, and maintain artefacts.

## Triggers

- New or changed supplier, contract or service arrangement.
- New or changed system, integration, data flow or access model.
- Process, organisation, role or delegated-authority change.
- Incident, control failure, material exception or override.
- New or changed legal, regulatory or framework obligation.
- Control performance drift or missed review date.
- Efficiency redesign from workflow 7.

## Steps

1. **Capture the change.** Record what changed, when, who initiated it, which artefacts are affected, and the source label.
2. **Assess governance implications.** Check against objectives, requirements, decision rights, supplier boundaries, controls, evidence and assurance. Identify new risks, removed risks, orphaned controls and gaps.
3. **Classify impact.** Use the risk tiers in [../methodology.md](../methodology.md). Escalate where the change touches supplier production access, privileged access, a control itself or a regulatory obligation.
4. **Update artefacts.** Revise process maps, accountability and decision rights matrices, control catalogue, evidence register and traceability matrix. Keep IDs stable; record version and effective date.
5. **Update tests.** Adjust assertions, sample basis and review frequency for affected controls. Schedule re-test before the next routine cycle where impact is elevated or critical.
6. **Identify emerging risks.** Look for patterns in exceptions, incidents, overrides, audit findings and control failures. Add them to the risk and requirement set with named owners.
7. **Recommend improvements.** Add `IMP-n` entries to [../templates/improvement-roadmap.md](../templates/improvement-roadmap.md) with priority, owner and measure.
8. **Set the review cadence.** Define when each artefact is reviewed and by whom. Tie review to change triggers as well as the calendar.
9. **Report the delta.** Summarise what changed, what artefacts were updated, what was not updated and why, and what requires human decision.

## Outputs

- Change impact assessments.
- Updated governance artefacts with version history.
- Revised assurance schedule.
- Emerging risk and improvement backlog.
- Delta report with open human decisions.

## Stop condition

Every affected artefact is updated or explicitly marked as awaiting change. Every affected control has a current test plan. No orphaned requirements or zombie controls remain.

## Gate

Run [../quality-gates.md](../quality-gates.md). Material risk acceptance and design approval stay with named humans.
