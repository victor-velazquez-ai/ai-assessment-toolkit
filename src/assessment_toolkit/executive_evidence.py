"""Tablas y gráficas de la entrega derivadas de resultados ejecutados."""
from .finance import data, field_at, project
from .io import ART, CASE, read_csv, read_json
from .report import money

PROBLEMS = {
    "field_diagnosis": ("Field diagnosis", "Procedure lookup delays closeout"),
    "document_capture": ("Document intake", "Rekeying certificates and expiration dates"),
    "order_status": ("Order status", "Shared spend across portal and desk"),
    "warranty_batches": ("Warranty", "One bad item can hold a batch"),
    "compliance_review": ("Compliance review", "Active review time still provisional"),
    "dispatch_support": ("Dispatch", "Reassign/route exceptions"),
    "recertification_notice": ("Recertification", "Late reminders"),
    "parts_catalog": ("Parts catalog", "Missing shared reference keys"),
    "escalation_summary": ("Escalation notes", "Active note time unverified"),
}


def compact_routes(ranked):
    routes = {row["case_id"]: row["route"] for row in ranked["routes"]}
    scope = {row["case_id"]: row for row in read_json(CASE / "case-scopes.json")}
    rows = []
    for row in [*ranked["priorities"], *ranked["pending"]]:
        key = row["case_id"]
        context = scope[key]
        route = routes.get(key, "Data task" if key == "parts_catalog" else "Defer")
        priority = f"{row['rank']} / {row['score']}" if "rank" in row else "Pending"
        rows.append([*PROBLEMS[key], priority, route, context["condition"], context["owner"]])
    return rows


def briefing(discovered, ranked, base, sensitivity, doc, context, variant):
    from .demos.d4 import actions
    levels = read_json(CASE / "readiness.json")["assets"]
    contract = read_json(CASE / "poc/contract.json")
    thresholds = contract["thresholds"]
    scenario_rows = []
    for name, row in doc["scenario"].items():
        name = name + " at M25" if variant and name == "Plan" else name
        crossing = row["payback_months"]
        irr = row["annual_irr"]
        scenario_rows.append([name, money(row["npv_usd"]), f"{crossing:.2f} mo" if crossing else "No crossing",
                              f"{row['net_roi']:.2%}", f"{irr:.2%}" if irr is not None else "Uninterpretable",
                              "Yes" if row["passes"] else "No"])
    poc = [
        ["Complete documents", "Correct mandatory fields on first normalized output",
         f"{thresholds['first_complete']}/{contract['scope']['size']} or more", "Elisa Ternlow"],
        ["Critical escapes", "Compare release candidate to the adjudicated reference",
         str(thresholds["critical_escapes"]), "Elisa Ternlow"],
        ["Active minutes", "Pair the same documents; include correction and held work",
         f"Median reduction ≥ {thresholds['median_reduction']:.0%}", "Elisa Ternlow"],
    ]
    return {
        **context, "queue": compact_routes(ranked),
        "ratification": "Nora Vennick signed written ratification BW-RAT-261204 on " + doc["date"] + ".",
        "volume": [[
            "Field procedure lookups",
            f"{discovered['interview_estimate']:,} → {discovered['eligible_orders']:,}",
            "Branch-reported lookup dated in the window → distinct eligible closed orders."
        ], *[
            [row["cohort"].replace("_", " ").title(),
             f"{row['resolved_without_ticket']:,}/{row['valid_requests']:,} ({row['rate']:.2%})",
             "Authenticated requests resolving without a ticket within the attribution window."]
            for row in base["portal"]
        ]],
        "readiness": [[asset["asset"], " / ".join("Pending" if n is None else str(n) for n in asset["levels"]),
                       "Parallel evaluation only" if actions(asset["permission"])["shadow"] else "Manual only",
                       asset["pending"]] for asset in levels],
        "poc": poc,
        "poc_scope": "Imani verifies family, queue, people and retention. Adjustment, if proposed, uses separate provider material. "
                     "The purchased and in-house offers are reviewed on paper. Service signs the evaluation results after six weeks.",
        "scenarios": scenario_rows,
        "sensitivity": [[row["lever"], money(row["npv_delta_usd"])] for row in sensitivity["impacts"]],
        "commitments": [
            ["Confirm matched documentary results and review process", "Elisa Ternlow", "End of week six"],
            ["Provide entitlement and rollback evidence per field family", "Imani Celwick", "2026-12-16"],
            ["Find removable contracted hours and confirm the discount basis", "Celia Orwick", "2026-12-16"],
            ["Decide any new spending request after evidence review", "Nora Vennick", "Next committee"],
        ],
    }


def charts(doc, variant):
    base_series = read_csv(ART / "D7/scenario-flows.csv")
    checkpoints = range(0, 37, 3)
    plan = [
        float(row["accumulated"]) for row in base_series if row["scenario"] == "Plan" and int(row["month"]) in checkpoints
    ]
    if variant:
        model = data(read_json(ART / "D2/discovery.json"))
        month = model["parameters"]["sensitivity"]["variant_field_month"]
        modified = project(model, model["scenarios"]["Plan"], field_at(model, month, own_ramp=True))[0]
        plan = [row["accumulated"] for row in modified if row["month"] in checkpoints]
    scenario = {"kind": "line", "categories": [str(month) for month in checkpoints], "series": [
        ["Plan", plan], *[[name, [float(row["accumulated"]) for row in base_series
                                  if row["scenario"] == name and int(row["month"]) in checkpoints]]
                         for name in ("Low", "Stress")]
    ]}
    lever_values = read_json(ART / "D7/sensitivity.json")["impacts"]
    levers = {"kind": "bar", "categories": [row["lever"] for row in lever_values],
              "series": [["Plan NPV change", [row["npv_delta_usd"] for row in lever_values]]]}
    return scenario, levers


def slides(doc, variant):
    source = doc["slides"]
    cap = doc["claims"][0]["screen"]
    plan_chart, sensitivities = charts(doc, variant)
    source[1]["visual"] = {"kind": "cards", "items": [
        ["Spending cap", cap, "Ratified in writing"],
        ["Evaluation scope", "120 documents", "One family · one queue · parallel"],
        ["Program", "Pending", "Low fails the finance screen"],
    ]}
    source[1]["body"] = "Six weeks of parallel evaluation under the East intake permission."
    source[4]["visual"] = {"kind": "table", "headers": ["Criterion", "Measurement", "Threshold", "Owner"],
                           "rows": doc["brief"]["poc"], "widths": [2.18, 4.7, 2.6, 2.17]}
    source[4]["body"] = "Spending approval and acceptance of results are separate decisions."
    source[5]["visual"] = plan_chart
    source[5]["body"] = (
        f"Plan NPV {doc['claims'][1]['screen']} · Low NPV {doc['claims'][2]['screen']} "
        f"· Low payback {doc['claims'][3]['screen']}."
    )
    queue = {"section": "Business priority and next action", "title": "Investigate field and authorize the document sample",
             "body": "Tied priority scores preserve different investment decisions.",
             "notes": "Sources: D3/priorities.json and D2/discovery.json. Nora preserves the field investigation. "
                      "Documents win the tie on evidence. Warranty stays with Imani's existing rules.",
             "visual": {"kind": "table", "headers": ["Opportunity", "Priority", "Route", "Next evidence"],
                        "rows": [[row[0], row[2], row[3], row[4]] for row in doc["brief"]["queue"][:4]],
                        "widths": [2.14, 1.22, 2.05, 6.24]}}
    bar = {"section": "Key sensitivities", "title": "Effectiveness and adoption move Plan NPV most",
           "body": "Relative +3% per lever · other inputs held fixed.",
           "notes": "See sensibilidad.xlsx / One lever. Explain one isolated change first. "
                    "The scenario comparison combines changes. Values originate in Python and the reconciled workbook.",
           "visual": sensitivities}
    record = {"section": "Decision record and handoff", "title": "Technical concurrence preceded ratification",
              "body": "Dec 3 · Service and IT concurred.\nDec 4 · Nora signed the bounded evaluation cap.\nA revoked-asset citation triggers fallback to manual.",
              "notes": "Sources: decision-record-v1.json, decision-record-v2.json, and handoff.json. "
                       "Service receives the next order through the supervisor after rollback."}
    return [*source[:3], queue, *source[3:6], bar, source[6], record]
