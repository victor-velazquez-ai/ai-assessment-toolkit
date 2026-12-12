#set page(paper: "us-letter", margin: (x: 0.75in, y: 0.66in), numbering: "1")
#set text(font: ("Segoe UI", "Helvetica Neue", "Arial", "Liberation Sans", "DejaVu Sans"), size: 11pt, fill: rgb("#213a48"))
#set par(leading: 0.62em)
#show heading: set text(fill: rgb("#142e43"))

#let brand = rgb("#14796d")
#let eyebrow(t) = text(fill: brand, weight: "bold", size: 10pt, t)
#let panel(t) = block(width: 100%, fill: rgb("#edf5f1"), inset: 13pt, radius: 5pt, t)
#let metric(label, amount, caption) = panel[
  #eyebrow(label)
  #v(3pt)
  #text(size: 17pt, weight: "bold", amount)
  #linebreak()
  #text(size: 9pt, caption)
]

#eyebrow[BRIARWELL EQUIPMENT SERVICES / DECISION BRIEF]
= Document evaluation and the program decision
#text("2026-12-04  |  month25-field-ramp-26a16cab")

#panel[#text("Document POC spending authorized. Program investment pending. Cap $26,291.65. 120 documents in one family and one queue, six weeks in parallel, without order writeback. Nora Vennick signed written ratification BW-RAT-261204 on 2026-12-04.")]

#grid(columns: (1fr, 1fr, 1fr), gutter: 9pt, metric("Evaluation cap", "$26,291.65", "Authorized spending"), metric("Baseline Low NPV", "-$26,093.45", "Criterion: at least $0"), metric("Baseline Low payback", "35.64 months", "Criterion: within 30 months"))

== What would change the decision
#text("Celia Orwick asks why the document evaluation continues when delayed field access makes Plan negative as well. The evaluation has its own cap and acceptance criteria; the program waits for evidence. Review the Low row in the scenario workbook and Imani Celwick's rights register. Bring signed document results, field rights by asset, field quality and timing, and reducible contract hours to Nora Vennick at the next committee. Finance must confirm the Low case meets both criteria.")

== Scale and source boundaries
#text("Field has 14,004 eligible closed orders. The portal resolved 36.40% of single-site and 47.33% of multi-site requests without tickets. Shared channel spend leaves portal cash at $0.")

#block[
#set text(size: 8.5pt)
#table(columns: (1.34fr, 1.18fr, 2fr), inset: 6pt, stroke: white, fill: (_, row) => if row == 0 { rgb("#d2e9e2") } else if calc.odd(row) { rgb("#f0f5f3") }, table.header([#strong[#text("Measure")]], [#strong[#text("Estimated / observed")]], [#strong[#text("Population or rule")]]),
[#text("Field procedure lookups")],
[#text("16,764 → 14,004")],
[#text("Branch-reported lookup dated in the window → distinct eligible closed orders.")],
[#text("Single Site Accounts")],
[#text("625/1,717 (36.40%)")],
[#text("Authenticated requests resolving without a ticket within the attribution window.")],
[#text("Multi Site Accounts")],
[#text("914/1,931 (47.33%)")],
[#text("Authenticated requests resolving without a ticket within the attribution window.")])
]

== Work to pursue and the next evidence
#text("Priority reflects the problem and supporting evidence. The queue determines the next authorized action.")

#block[
#set text(size: 8.5pt)
#table(columns: (1.04fr, 1.21fr, .73fr, .82fr, 1.65fr, .85fr), inset: 6pt, stroke: white, fill: (_, row) => if row == 0 { rgb("#d2e9e2") } else if calc.odd(row) { rgb("#f0f5f3") }, table.header([#strong[#text("Opportunity")]], [#strong[#text("Observed problem")]], [#strong[#text("Priority")]], [#strong[#text("Route")]], [#strong[#text("Next evidence")]], [#strong[#text("Owner")]]),
[#text("Document intake")],
[#text("Rekeying certificates and expiration dates")],
[#text("1 / 17")],
[#text("Assistive AI")],
[#text("POC acceptance and next-family authorization")],
[#text("Elisa Ternlow")],
[#text("Field diagnosis")],
[#text("Procedure lookup delays closeout")],
[#text("2 / 17")],
[#text("Assistive AI")],
[#text("Field rights by asset, measured time and signed contract reduction")],
[#text("Mateo Darvick")],
[#text("Warranty")],
[#text("One bad item can hold a batch")],
[#text("3 / 16")],
[#text("Rules")],
[#text("Reopen when intake needs documented judgment")],
[#text("Imani Celwick")],
[#text("Order status")],
[#text("Shared spend across portal and desk")],
[#text("4 / 13")],
[#text("Rules")],
[#text("Channel schedule, comparable cohorts and avoidable cost")],
[#text("Celia Orwick")],
[#text("Compliance review")],
[#text("Active review time still provisional")],
[#text("Pending")],
[#text("Defer")],
[#text("Sources, control owner and 6.35 active hours per review")],
[#text("Elisa Ternlow")],
[#text("Dispatch")],
[#text("Reassign/route exceptions")],
[#text("Pending")],
[#text("Defer")],
[#text("Separate 187 exceptions from configuration errors")],
[#text("Mateo Darvick")],
[#text("Recertification")],
[#text("Late reminders")],
[#text("Pending")],
[#text("Rules")],
[#text("Check delivery cohorts for 248 late notices")],
[#text("Elisa Ternlow")],
[#text("Parts catalog")],
[#text("Missing shared reference keys")],
[#text("Pending")],
[#text("Data task")],
[#text("Map the 793 references without a shared key")],
[#text("Imani Celwick")],
[#text("Escalation notes")],
[#text("Active note time unverified")],
[#text("Pending")],
[#text("Defer")],
[#text("Authorize text and verify assumed 4.25 active minutes")],
[#text("Elisa Ternlow")])
]

== Readiness, authorization and controls
#block[
#set text(size: 8.5pt)
#table(columns: (1.35fr, .85fr, 1.35fr, 2.26fr), inset: 6pt, stroke: white, fill: (_, row) => if row == 0 { rgb("#d2e9e2") } else if calc.odd(row) { rgb("#f0f5f3") }, table.header([#strong[#text("Scope")]], [#strong[#text("Levels")]], [#strong[#text("Next action allowed")]], [#strong[#text("Evidence pending")]]),
[#text("East intake / second certificate family")],
[#text("4 / 4 / 3 / 4")],
[#text("Manual only")],
[#text("Imani Celwick · 2026-11-30 · supply second-family permission or keep manual")],
[#text("East intake / POC family")],
[#text("4 / 4 / 3 / 4")],
[#text("Parallel evaluation only")],
[#text("Imani Celwick · 2026-12-08 · demonstrate reversal before considering draft write")],
[#text("Field / Hinge assemblies")],
[#text("2 / 2 / 1 / Pending")],
[#text("Manual only")],
[#text("Imani Celwick · 2026-12-10 · reconcile entitlement, manual revision and asset")],
[#text("Account portal")],
[#text("3 / 3 / 2 / 2")],
[#text("Manual only")],
[#text("Imani Celwick · 2026-12-09 · demonstrate isolation by account and incident routing")])
]

#figure(image("../../D5/arquitectura.png", width: 94%), caption: [Proposed architecture and permission branch. Simulation.])

== Evaluation accepted only after review
#text("Imani verifies family, queue, people and retention. Adjustment, if proposed, uses separate provider material. The purchased and in-house offers are reviewed on paper. Service signs the evaluation results after six weeks.")

#block[
#set text(size: 8.5pt)
#table(columns: (1.05fr, 2fr, 1.0fr, .8fr), inset: 6pt, stroke: white, fill: (_, row) => if row == 0 { rgb("#d2e9e2") } else if calc.odd(row) { rgb("#f0f5f3") }, table.header([#strong[#text("Criterion")]], [#strong[#text("Measurement point")]], [#strong[#text("Threshold")]], [#strong[#text("Owner")]]),
[#text("Complete documents")],
[#text("Correct mandatory fields on first normalized output")],
[#text("105/120 or more")],
[#text("Elisa Ternlow")],
[#text("Critical escapes")],
[#text("Compare release candidate to the adjudicated reference")],
[#text("0")],
[#text("Elisa Ternlow")],
[#text("Active minutes")],
[#text("Pair the same documents; include correction and held work")],
[#text("Median reduction ≥ 45%")],
[#text("Elisa Ternlow")])
]

== Program economics
#text("Plan NPV is -$50,529.78. Baseline Low NPV is -$26,093.45 with payback of 35.64 months. Baseline Stress NPV is -$110,813.13 with no crossing in 36 months. The delayed access case makes Plan fail as well. Field starts at 54% in its first year of use.")

#text("Nominal USD, 36 months. Working effective annual discount 10.65%. Low must have nonnegative NPV and simple payback within 30 months.")

#block[
#set text(size: 8.5pt)
#table(columns: (1fr, 1.18fr, 1.12fr, .86fr, .9fr, .86fr), inset: 6pt, stroke: white, fill: (_, row) => if row == 0 { rgb("#d2e9e2") } else if calc.odd(row) { rgb("#f0f5f3") }, table.header([#strong[#text("Scenario")]], [#strong[#text("NPV")]], [#strong[#text("Payback")]], [#strong[#text("Net ROI")]], [#strong[#text("Annual IRR")]], [#strong[#text("Meets both")]]),
[#text("Plan at M25")],
[#text("-$50,529.78")],
[#text("No crossing")],
[#text("-14.41%")],
[#text("-9.75%")],
[#text("No")],
[#text("Low")],
[#text("-$26,093.45")],
[#text("35.64 mo")],
[#text("1.10%")],
[#text("0.76%")],
[#text("No")],
[#text("Stress")],
[#text("-$110,813.13")],
[#text("No crossing")],
[#text("-38.02%")],
[#text("-29.43%")],
[#text("No")])
]

#figure(image("../../D7/scenario-cash.png", width: 92%), caption: [Baseline scenario cash balance, month 0 to 36.])

== One lever at a time
#text("Each row applies the same 3% relative change to Plan. Other inputs stay fixed and adoption is capped at 100%.")

#block[
#set text(size: 8.5pt)
#table(columns: (2fr, 1fr), inset: 6pt, stroke: white, fill: (_, row) => if row == 0 { rgb("#d2e9e2") } else if calc.odd(row) { rgb("#f0f5f3") }, table.header([#strong[#text("Lever")]], [#strong[#text("Plan NPV change")]]),
[#text("Construction")],
[#text("-$4,229.76")],
[#text("Fixed operations")],
[#text("-$1,414.48")],
[#text("Adoption")],
[#text("$7,433.25")],
[#text("Effectiveness")],
[#text("$7,472.14")])
]

== Commitments before returning to committee
#block[
#set text(size: 8.5pt)
#table(columns: (3fr, 1.3fr, 1fr), inset: 6pt, stroke: white, fill: (_, row) => if row == 0 { rgb("#d2e9e2") } else if calc.odd(row) { rgb("#f0f5f3") }, table.header([#strong[#text("Action")]], [#strong[#text("Owner")]], [#strong[#text("Due")]]),
[#text("Confirm matched documentary results and review process")],
[#text("Elisa Ternlow")],
[#text("End of week six")],
[#text("Provide entitlement and rollback evidence per field family")],
[#text("Imani Celwick")],
[#text("2026-12-16")],
[#text("Find removable contracted hours and confirm the discount basis")],
[#text("Celia Orwick")],
[#text("2026-12-16")],
[#text("Decide any new spending request after evidence review")],
[#text("Nora Vennick")],
[#text("Next committee")])
]

== Evidence references
- #text("POC_CAP · inversion.xlsx / Today and POC!B18 · $26,291.65")
- #text("PLAN_NPV · inversion.xlsx / Metrics!B6 · -$50,529.78")
- #text("LOW_NPV · sensibilidad.xlsx / Metrics!B3 · -$26,093.45")
- #text("LOW_PAYBACK · sensibilidad.xlsx / Metrics!C3 · 35.64 months")
- #text("FIELD_ORDERS · D2/discovery.json / eligible_orders · 14,004")
- #text("PORTAL_SINGLE · inversion.xlsx / Portal cohort!D2 · 36.40%")
- #text("PORTAL_MULTI · inversion.xlsx / Portal cohort!D3 · 47.33%")

#text("Dates and sample scope: POC-EAST-261130-v1. Rights and rollback: IT-RIGHTS-27. Spending authority: BW-RAT-261204. Procurement evidence: AP-2611-1842.")
