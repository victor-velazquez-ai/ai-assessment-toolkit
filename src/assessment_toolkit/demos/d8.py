"""Entrega ejecutiva versionada, regeneración y traspaso."""
from __future__ import annotations

from ..case import verify_frozen
from ..io import ART, CASE, file_hash, read_json, write_csv, write_json, write_text

D2 = ART / "D2/discovery.json"
D3 = ART / "D3/priorities.json"
D5 = ART / "D5/poc-results.json"
D6 = ART / "D6/model.json"
D7 = ART / "D7/sensitivity.json"

DECISION = "Document POC spending authorized. Program investment pending."
OBJECTION = (
    "Celia Orwick asks why the program is pending when Plan is positive. Review the Low row in "
    "the scenario workbook and Imani Celwick's rights register. Bring signed document results, "
    "field rights by asset, field quality and timing, and reducible contract hours to Nora Vennick "
    "at the next committee. Finance must confirm the Low case meets both criteria."
)
OBJECTION_MONTH25 = (
    "Celia Orwick asks why the document evaluation continues when delayed field access makes Plan negative as well. "
    "The evaluation has its own cap and acceptance criteria; the program waits for evidence. Review the Low row in "
    "the scenario workbook and Imani Celwick's rights register. Bring signed document results, "
    "field rights by asset, field quality and timing, and reducible contract hours to Nora Vennick "
    "at the next committee. Finance must confirm the Low case meets both criteria."
)


def money(value):
    return f"${value:,.2f}" if value >= 0 else f"-${abs(value):,.2f}"


def claim(key, value, screen, source, period, population, decision):
    return {"id": key, "value": value, "screen": screen, "source": source, "period": period,
            "population": population, "decision": decision}


def delivery_data(variant):
    frozen = verify_frozen()
    discovered, ranked, base, sensitivity = [read_json(path) for path in (D2, D3, D6, D7)]
    if ranked["discovery_sha256"] != file_hash(D2) or base["discovery_sha256"] != file_hash(D2):
        raise ValueError("D3 o D6 apuntan a otra salida SQL")
    if sensitivity["model_sha256"] != file_hash(D6):
        raise ValueError("D7 apunta a otra salida del modelo")
    governance = read_json(CASE / "decision-governance.json")
    date = governance["records"][-1]["date"]
    cap = base["poc"]["spending_cap"]
    scenarios = sensitivity["scenarios"]
    plan = scenarios["Plan"] if not variant else sensitivity["variants"]["ramp_by_field_use_year"]
    low, stress = scenarios["Low"], scenarios["Stress"]
    objection = OBJECTION_MONTH25 if variant else OBJECTION
    evidence_plan = "inversion.xlsx / Metrics!B6" if variant else "inversion.xlsx / Metrics!B2"
    verdict = ("The delayed access case makes Plan fail as well. Field starts at 54% in its first year of use."
               if variant else "Plan meets the numerical screen. The Low scenario fails both criteria.")
    status = f"{DECISION} Cap {money(cap)}."
    scope = "120 documents in one family and one queue, six weeks in parallel, without order writeback."
    low_cross = f"{low['payback_months']:.2f} months"
    order_count = f"{discovered['eligible_orders']:,}"
    cohorts = [f"{row['rate']:.2%}" for row in discovered["portal"]]
    claims = [
        claim("POC_CAP", cap, money(cap), "inversion.xlsx / Today and POC!B18", "Six weeks", scope, DECISION),
        claim("PLAN_NPV", plan["npv_usd"], money(plan["npv_usd"]), evidence_plan, "36 months",
              "Conditional program coverage", DECISION),
        claim("LOW_NPV", low["npv_usd"], money(low["npv_usd"]), "sensibilidad.xlsx / Metrics!B3",
              "36 months", "Baseline Low scope", DECISION),
        claim("LOW_PAYBACK", low["payback_months"], low_cross, "sensibilidad.xlsx / Metrics!C3",
              "36 months", "Baseline Low scope", DECISION),
        claim("FIELD_ORDERS", discovered["eligible_orders"], order_count, "D2/discovery.json / eligible_orders",
              "2025-11-01 to 2026-11-01 UTC", "Distinct closed orders with eligible lookup", "Investigate"),
        claim("PORTAL_SINGLE", discovered["portal"][0]["rate"], cohorts[0], "inversion.xlsx / Portal cohort!D2",
              "2025-11-01 to 2026-11-01 UTC", "Single-site authenticated status requests", "Await marginal terms"),
        claim("PORTAL_MULTI", discovered["portal"][1]["rate"], cohorts[1], "inversion.xlsx / Portal cohort!D3",
              "2025-11-01 to 2026-11-01 UTC", "Multi-site authenticated status requests", "Await marginal terms"),
    ]
    for item in claims:
        item["as_of"] = date
        item["format"] = "display as shown in screen"
    claims[1]["criterion_passed"] = plan["passes"]
    claims[2]["criterion_passed"] = low["passes"]
    scope_text = (
        f"Field has {order_count} eligible closed orders. The portal resolved {cohorts[0]} of single-site "
        f"and {cohorts[1]} of multi-site requests without tickets. Shared channel spend leaves portal cash at $0."
    )
    plan_value = money(plan["npv_usd"])
    scenario_text = (
        f"Plan NPV is {plan_value}. Baseline Low NPV is {money(low['npv_usd'])} with payback of {low_cross}. "
        f"Baseline Stress NPV is {money(stress['npv_usd'])} with no crossing in 36 months. {verdict}"
    )
    cutoff = base["discount_annual"]
    finance_rule = f"Nominal USD, 36 months. Working effective annual discount {cutoff:.2%}. Low must have nonnegative NPV and simple payback within 30 months."
    note_2 = (
        f"{status} Scope: {scope}\n"
        f"{'With field access in month 25, Plan also fails.' if variant else 'Plan meets the numerical screen, conditional on evidence.'} "
        f"Plan NPV {plan_value}; Low NPV {money(low['npv_usd'])}; Low payback {low_cross}.\n"
        f"{finance_rule}\n{objection}\nSource: {evidence_plan}; sensibilidad.xlsx / Metrics!B3:C3; IT-RIGHTS-27. "
        f"Celia and Imani return with the evidence on {governance['handoff']['next_check']}."
    )
    notes_scope = f"{scope_text} Sources: D2/discovery.json; AP-2611-1842. The two account groups have different populations."
    notes_poc = (
        "The spending decision opens six parallel weeks. Acceptance at week six requires at least 105 first outputs "
        "complete, zero critical escapes after review, and at least 45% median paired reduction. "
        "Elisa verifies outputs and active time; Imani verifies treatment. Imani's authorization covers only the frozen sample. "
        "Source: POC-EAST-261130-v1."
    )
    slides = [
        {"section": "Decision briefing", "title": "Document evaluation and the program decision",
         "body": "Capital request and evidence for the next committee", "notes": status},
        {"section": "Decision at this meeting", "title": "Authorize the bounded document evaluation",
         "body": f"Spending cap {money(cap)}\n120 documents in parallel.\nProgram investment stays pending.", "notes": note_2},
        {"section": "Work and evidence", "title": "Field is the strategic question",
         "body": f"{order_count} eligible closed orders.\nPortal resolved {cohorts[0]} / {cohorts[1]} without a ticket.\nPortal cash recognized: $0.",
         "notes": notes_scope},
        {"section": "Execution order", "title": "Keep authorization tied to the action",
         "body": "Documents: bounded parallel evaluation.\nWarranty: existing rules workflow.\nField: authorization per asset before lookup.",
         "notes": "D3 records both votes and Nora's reason. D4 ties permissions to purpose and family. Proposed architecture; see IT-RIGHTS-27."},
        {"section": "Acceptance at six weeks", "title": "Measure the first output and the release",
         "body": "At least 105 complete first outputs.\nZero critical escapes after review.\nAt least 45% median paired time reduction.", "notes": notes_poc},
        {"section": "Nominal USD over 36 months", "title": "A weak Low case keeps the program pending",
         "body": f"Plan NPV {plan_value}.\nBaseline Low NPV {money(low['npv_usd'])}.\nBaseline Low payback {low_cross}.",
         "notes": f"{scenario_text} {finance_rule} Source: {evidence_plan}; sensibilidad.xlsx / Metrics!B3:C4."},
        {"section": "Next committee", "title": "Return with rights and reducible hours",
         "body": "Service brings quality and paired timing.\nIT brings rights, rollback and coverage.\nFinance confirms which payment can change.",
         "notes": f"{objection} Return date {governance['handoff']['next_check']}."}
    ]
    version = f"{'month25-field-ramp' if variant else 'baseline'}-{frozen['sha256'][:8]}"
    doc = {
        "version": version, "date": date, "decision": status, "claims": claims, "slides": slides,
        "scenario": {"Plan": plan, "Low": low, "Stress": stress},
        "scope": scope, "governance": governance,
        "reviewed_catalog": ranked.get("reviewed_catalog", {}).get("version"),
        "dependency_hashes": {
            path.relative_to(ART).as_posix(): file_hash(path) for path in (D2, D3, D6, D7)
        },
        "pages": [
            [("Action today", f"{status} {scope} The initial evaluation has zero cash benefit."),
             ("Evidence and priority", scope_text),
             ("Permissions and architecture", "Approve access by actor, asset, version and purpose before retrieval. "
              "Use the service app in read mode. Route conflicts and revoked assets to the supervisor.")],
            [("Evaluation contract", notes_poc), ("Economics", scenario_text), ("Finance criterion", finance_rule)],
            [("The next decision", objection),
             ("Commitments and handoff", f"{governance['handoff']['primary']} takes intake. "
              f"{governance['handoff']['alternate']} covers the alternate route. "
              f"Exercise the permission alert and manual path by {governance['handoff']['next_check']}.")]
        ],
    }
    from ..executive_evidence import briefing, slides
    doc["brief"] = briefing(discovered, ranked, base, sensitivity, doc, {
        "objection": objection, "scope_text": scope_text, "scenario_text": scenario_text,
        "finance_rule": finance_rule,
    }, variant)
    doc["slides"] = slides(doc, variant)
    return doc


def render(output, variant=False):
    from ..deck import build
    from ..report import report
    doc = delivery_data(variant)
    output.mkdir(parents=True, exist_ok=True)
    write_json(output / "decision.json", doc)
    write_json(output / "claims.json", doc["claims"])
    write_text(output / "informe.typ", report(doc))
    write_text(output / "speaker-notes.md", "\n\n".join(
        f"## Slide {index} — {card['title']}\n\n{card['notes']}"
        for index, card in enumerate(doc["slides"], 1)) + "\n")
    build(output / "decision.pptx", doc)
    cap = doc["claims"][0]["value"]
    for record in doc["governance"]["records"]:
        details = {**record}
        if record["version"] == "v2":
            details["authorized_cap_usd"] = cap
        write_json(output / f"decision-record-{record['version']}.json", details)
    write_csv(output / "session-cards.csv", doc["governance"]["sessions"])
    return doc


def handoff(output, doc):
    from .d5 import reverse, trace
    from ..io import CASE
    spec = read_json(CASE / "architecture.json")
    alarm = {
        "label": "simulación",
        "observed": {"order": spec["order"], "entitlement": "revoked", "citation_emitted": True},
        "alarm_fired": True,
        "decision": "Pause cohort expansion and restore manual handling",
    }
    reversal = reverse(spec)
    next_order = trace({**spec, "order": "WO-ELM"}, state="rolled_back")
    if not reversal["lookup_disabled"] or next_order["retrievals"] != 0 or next_order["destination"] != "supervisor":
        raise ValueError("La reversión no confirmó la próxima orden en manual")
    write_json(output / "handoff.json", {
        **doc["governance"]["handoff"], "release": doc["version"],
        "repository": "ai-assessment-toolkit", "trace_source": "artifacts/D5/field-traces.json",
        "workbook": "inversion.xlsx", "decision_record": "decision-record-v2.json",
        "primary_owner_for_correction": "Imani Celwick",
        "correction_due": doc["governance"]["handoff"]["next_check"],
        "reopen_evidence": "Permission before retrieval proven on this asset and a new IT authorization.",
        "regression": alarm, "rollback": reversal, "next_order": next_order,
        "gates": [
            {"step": "Document POC", "accept": "Elisa verifies outputs and time; Imani verifies handling; Nora decides next spending."},
            {"step": "Document MVP", "accept": "Elisa accepts cohort results, Imani accepts reversal and on-call, Nora approves scope."},
            {"step": "Operation", "accept": "Service and IT accept operation; Nora authorizes expansion after both signatures."},
        ],
    })


def run(output, view="asm-7-1", complete=False):
    doc = render(output)
    variant = render(output / "month25", variant=True)
    if complete:
        if not D5.is_file() or not doc["reviewed_catalog"]:
            raise ValueError("Faltan D5 o el cotejo que alimenta D8")
        handoff(output, doc)
    write_json(output / "delivery-state.json", {
        "state": "awaiting Office and Typst validation" if complete else "provisional",
        "version": doc["version"], "variant": variant["version"],
        "d5_sha256": file_hash(D5) if complete else None,
    })
    if view == "asm-1-2":
        session = doc["governance"]["sessions"][0]
        print(f"Cinco sesiones · S1: {session['question']}\n{session['fallback']}")
    elif view == "asm-7-2":
        for record in doc["governance"]["records"]:
            print(f"{record['version']} · {record['date']} · {record['status']}")
        if complete:
            print("simulación · alarma por permiso → reversión → próxima orden derivada a supervisor")
    else:
        print(doc["decision"])
        print("Plan VAN · " + doc["claims"][1]["screen"] + " → " + variant["claims"][1]["screen"])
        print("Rampa propia del campo desde el mes 25 · 54% durante el primer año de uso")
    return doc, variant
