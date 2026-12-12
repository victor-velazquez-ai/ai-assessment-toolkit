"""Fuente Typst de la entrega ejecutiva, con tablas y figuras trazables."""
import json

FONT = '("Segoe UI", "Helvetica Neue", "Arial", "Liberation Sans", "DejaVu Sans")'
PAGE = f'''#set page(paper: "us-letter", margin: (x: 0.75in, y: 0.66in), numbering: "1")
#set text(font: {FONT}, size: 11pt, fill: rgb("#213a48"))
#set par(leading: 0.62em)
#show heading: set text(fill: rgb("#142e43"))
'''
PALETTE = '''#let brand = rgb("#14796d")
#let eyebrow(t) = text(fill: brand, weight: "bold", size: 10pt, t)
#let panel(t) = block(width: 100%, fill: rgb("#edf5f1"), inset: 13pt, radius: 5pt, t)
#let metric(label, amount, caption) = panel[
  #eyebrow(label)
  #v(3pt)
  #text(size: 17pt, weight: "bold", amount)
  #linebreak()
  #text(size: 9pt, caption)
]
'''


def literal(value):
    return "#text(" + json.dumps(str(value), ensure_ascii=False) + ")"


def grid(headers, rows, columns=""):
    width = columns or "(" + ", ".join("1fr" for _ in headers) + ",)"
    title = ", ".join(f"[#strong[{literal(value)}]]" for value in headers)
    values = ",\n".join(f"[{literal(value)}]" for row in rows for value in row)
    return (
        "#block[\n#set text(size: 8.5pt)\n"
        f"#table(columns: {width}, inset: 6pt, stroke: white, "
        'fill: (_, row) => if row == 0 { rgb("#d2e9e2") } else if calc.odd(row) { rgb("#f0f5f3") }, '
        f"table.header({title}),\n{values})\n]"
    )


def money(amount):
    return f"${amount:,.2f}" if amount >= 0 else f"-${abs(amount):,.2f}"


def report(doc):
    claims = {item["id"]: item for item in doc["claims"]}
    context = doc["brief"]
    report_root = "../.." if doc["version"].startswith("month25") else ".."
    metrics = [
        ("Evaluation cap", claims["POC_CAP"]["screen"], "Authorized spending"),
        ("Baseline Low NPV", claims["LOW_NPV"]["screen"], "Criterion: at least $0"),
        ("Baseline Low payback", claims["LOW_PAYBACK"]["screen"], "Criterion: within 30 months"),
    ]
    metric_items = ", ".join("metric(" + ", ".join(json.dumps(value) for value in row) + ")" for row in metrics)
    report = [
        PAGE, PALETTE, '#eyebrow[BRIARWELL EQUIPMENT SERVICES / DECISION BRIEF]',
        "= Document evaluation and the program decision", literal(f"{doc['date']}  |  {doc['version']}"), "",
        "#panel[" + literal(doc["decision"] + " " + doc["scope"] + " " + context["ratification"]) + "]", "",
        f"#grid(columns: (1fr, 1fr, 1fr), gutter: 9pt, {metric_items})", "",
        "== What would change the decision", literal(context["objection"]), "",
        "== Scale and source boundaries", literal(context["scope_text"]), "",
        grid(["Measure", "Estimated / observed", "Population or rule"], context["volume"], "(1.34fr, 1.18fr, 2fr)"), "",
        "== Work to pursue and the next evidence",
        literal("Priority reflects the problem and supporting evidence. The queue determines the next authorized action."), "",
        grid(["Opportunity", "Observed problem", "Priority", "Route", "Next evidence", "Owner"],
             context["queue"], "(1.04fr, 1.21fr, .73fr, .82fr, 1.65fr, .85fr)"), "",
        "== Readiness, authorization and controls",
        grid(["Scope", "Levels", "Next action allowed", "Evidence pending"],
             context["readiness"], "(1.35fr, .85fr, 1.35fr, 2.26fr)"), "",
        f'#figure(image("{report_root}/D5/arquitectura.png", width: 94%), caption: [Proposed architecture and permission branch. Simulation.])', "",
        "== Evaluation accepted only after review", literal(context["poc_scope"]), "",
        grid(["Criterion", "Measurement point", "Threshold", "Owner"], context["poc"],
             "(1.05fr, 2fr, 1.0fr, .8fr)"), "",
        "== Program economics", literal(context["scenario_text"]), "", literal(context["finance_rule"]), "",
        grid(["Scenario", "NPV", "Payback", "Net ROI", "Annual IRR", "Meets both"],
             context["scenarios"], "(1fr, 1.18fr, 1.12fr, .86fr, .9fr, .86fr)"), "",
        f'#figure(image("{report_root}/D7/scenario-cash.png", width: 92%), caption: [Baseline scenario cash balance, month 0 to 36.])', "",
        "== One lever at a time",
        literal("Each row applies the same 3% relative change to Plan. Other inputs stay fixed and adoption is capped at 100%."), "",
        grid(["Lever", "Plan NPV change"], context["sensitivity"], "(2fr, 1fr)"), "",
        "== Commitments before returning to committee",
        grid(["Action", "Owner", "Due"], context["commitments"], "(3fr, 1.3fr, 1fr)"), "",
        "== Evidence references",
        *[f"- {literal(item['id'] + ' · ' + item['source'] + ' · ' + item['screen'])}" for item in doc["claims"]],
        "", literal("Dates and sample scope: POC-EAST-261130-v1. Rights and rollback: IT-RIGHTS-27. "
                    "Spending authority: BW-RAT-261204. Procurement evidence: AP-2611-1842."), "",
    ]
    return "\n".join(report)
