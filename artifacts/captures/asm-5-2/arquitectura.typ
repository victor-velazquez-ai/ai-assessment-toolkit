#set page(width: 10in, height: auto, margin: (x: 0.42in, y: 0.36in))
#set text(font: ("Segoe UI", "Helvetica Neue", "Arial", "Liberation Sans", "DejaVu Sans"), size: 13pt, fill: rgb("#142e43"))
#let card(c, t) = block(fill: c, width: 100%, inset: 9pt, radius: 6pt, t)
#let teal = rgb("#deefe8")
#let neutral = rgb("#edf2f3")
#let hold = rgb("#f7e3db")
= Field lookup and entitlement
#text(weight: "bold", fill: rgb("#14796d"))[PROPOSED ARCHITECTURE · SIMULATION]

#grid(columns: (1fr, auto, 1.15fr, auto, 1.42fr), gutter: 8pt, align: horizon,
card(neutral)[*Technician app*\ Assigned order #box[#text("WO-FINCH")]], [→],
card(neutral)[*Read-only lookup service*\ Resolve order and asset], [→],
card(teal)[*Entitlement before retrieval*\ Actor · asset · purpose · revision])
#v(12pt)
#grid(columns: (1fr, 1fr), gutter: 12pt,
card(teal)[*Access confirmed*\ Versioned manual library → cited read-only answer\ #text("BR-MN-140 · 2026.08-r3 § 4.2")],
card(hold)[*Revoked right or conflicting guidance*\ Abstain → supervisor queue\ #text("0 retrievals if access is revoked.")])
#v(12pt)
#grid(columns: (1fr, 1fr, 1fr), gutter: 9pt,
card(neutral)[*Trace and audit*\ Entitlement, revision and citation],
card(neutral)[*Permission alarm*\ Denied asset cited or retrieved],
card(neutral)[*Evaluation harness*\ Rights, abstention and timing by family])
#v(12pt)
#card(rgb("#ebedef"))[#text(fill: rgb("#56636a"))[*Discarded alternative* · A managed-suite connector filters after retrieval. A denied asset could already have been read.]]
