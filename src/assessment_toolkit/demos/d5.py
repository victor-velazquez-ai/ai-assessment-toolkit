"""Simulación de permisos previos y contrato documental congelado."""
from __future__ import annotations

from ..case import verify_frozen
from ..io import CASE, read_json, write_json, write_text
from ..poc import controls, reference_rows
from ..report import FONT, literal


def trace(spec, state):
    from datetime import date
    version = spec["manuals"][0]["version"]
    request = {"actor": spec["assigned_actor"], "asset": spec["asset"], "version": version,
               "purpose": spec["purpose"]}
    allowed = state not in {"revoked", "rolled_back"} and any(
        all(row[key] == value for key, value in request.items())
        and row["decision"] == "allow" and date.fromisoformat(row["expires"]) >= date.fromisoformat(spec["date"])
        for row in spec["rights"]
    )
    steps = ["authenticate technician", "resolve assigned order and asset", "check entitlement before retrieval"]
    result = {"order": spec["order"], **request, "simulation": True, "entitlement": "allow" if allowed else "deny"}
    if not allowed:
        steps += ["abstain", "route manual to supervisor"]
        return {**result, "steps": steps, "retrievals": 0, "destination": "supervisor",
                "cause": "retrieval disabled by rollback" if state == "rolled_back" else "asset access revoked",
                "citations": []}
    manuals = [row for row in spec["manuals"] if row["asset"] == spec["asset"] and row["version"] == version]
    steps += ["retrieve authorized revision"]
    if not manuals or state == "conflict":
        steps += ["abstain on conflicting source", "route manual to supervisor"]
        return {**result, "steps": steps, "retrievals": len(manuals), "destination": "supervisor",
                "cause": "conflicting procedures" if manuals else "no matching revision", "citations": []}
    manual = manuals[0]
    steps += ["show cited procedure in read-only mode"]
    return {**result, "steps": steps, "retrievals": len(manuals), "destination": "technician",
            "procedure": manual["procedure"],
            "citations": [{"manual_id": manual["id"], "version": manual["version"], "section": manual["section"]}]}


def reverse(spec):
    result = trace(spec, "rolled_back")
    return {"lookup_disabled": result["retrievals"] == 0, "retain_trace_reference": "WO-FINCH / entitlement rehearsal",
            "response": "Supervisor receives the next order in manual workflow.", "owner": "Imani Celwick"}


def diagram(traces):
    allowed = traces["permitted"]
    revoked = traces["revoked"]
    citation = allowed["citations"][0]
    return (
        '#set page(width: 10in, height: auto, margin: (x: 0.42in, y: 0.36in))\n'
        f'#set text(font: {FONT}, size: 13pt, fill: rgb("#142e43"))\n'
        '#let card(c, t) = block(fill: c, width: 100%, inset: 9pt, radius: 6pt, t)\n'
        '#let teal = rgb("#deefe8")\n'
        '#let neutral = rgb("#edf2f3")\n'
        '#let hold = rgb("#f7e3db")\n'
        '= Field lookup and entitlement\n'
        '#text(weight: "bold", fill: rgb("#14796d"))[PROPOSED ARCHITECTURE · SIMULATION]\n\n'
        '#grid(columns: (1fr, auto, 1.15fr, auto, 1.42fr), gutter: 8pt, align: horizon,\n'
        'card(neutral)[*Technician app*\\ Assigned order ' + "#box[" + literal(allowed["order"]) + "]" + '], [→],\n'
        'card(neutral)[*Read-only lookup service*\\ Resolve order and asset], [→],\n'
        'card(teal)[*Entitlement before retrieval*\\ Actor · asset · purpose · revision])\n'
        '#v(12pt)\n'
        '#grid(columns: (1fr, 1fr), gutter: 12pt,\n'
        'card(teal)[*Access confirmed*\\ '
        'Versioned manual library → cited read-only answer\\ '
        + literal(citation["manual_id"] + " · " + citation["version"] + " § " + citation["section"]) + '],\n'
        'card(hold)[*Revoked right or conflicting guidance*\\ Abstain → supervisor queue\\ '
        + literal(str(revoked["retrievals"]) + " retrievals if access is revoked.") + '])\n'
        '#v(12pt)\n'
        '#grid(columns: (1fr, 1fr, 1fr), gutter: 9pt,\n'
        'card(neutral)[*Trace and audit*\\ Entitlement, revision and citation],\n'
        'card(neutral)[*Permission alarm*\\ Denied asset cited or retrieved],\n'
        'card(neutral)[*Evaluation harness*\\ Rights, abstention and timing by family])\n'
        '#v(12pt)\n'
        '#card(rgb("#ebedef"))[#text(fill: rgb("#56636a"))[*Discarded alternative* · '
        'A managed-suite connector filters after retrieval. A denied asset could already have been read.]]\n'
    )

def run(output, view="asm-5-1"):
    frozen = verify_frozen()
    spec = read_json(CASE / "architecture.json")
    contract, _refs = reference_rows()
    traces = {key: trace(spec, state) for key, state in (
        ("permitted", "allowed"), ("revoked", "revoked"), ("contradiction", "conflict")
    )}
    if (not traces["permitted"]["citations"] or traces["revoked"]["retrievals"] != 0
        or traces["permitted"]["order"] != traces["revoked"]["order"]
        or traces["contradiction"]["destination"] != "supervisor"):
        raise ValueError("El recorrido incumple el límite de permiso o de abstención")
    registered = read_json(CASE / "decision-governance.json")["records"][-1]
    scores, audit = controls()
    result = {"label": "simulación", "contract": contract["id"], "controls": scores,
              "valid_sample": len(_refs), "frozen_sha256": frozen["sha256"],
              "authorization": {"scope": contract["scope"], "spending_status": registered["status"],
                                "spending_authority": registered["signed_by"]},
              "results_acceptance": "Separate Service decision at the close of week six.",
              "traces": traces}
    write_json(output / "poc-results.json", result)
    write_json(output / "contract.json", contract)
    write_json(output / "architecture-decision.json", {
        "label": "arquitectura propuesta", "options": spec["platforms"],
        "document_offer_review": spec["documents_offers"], "supervised_draft": spec["supervised_draft"],
    })
    write_json(output / "field-traces.json", traces)
    for key, records in audit.items():
        write_json(output / f"control-{key}.json", records)
    write_text(output / "arquitectura.typ", diagram(traces))
    if view == "asm-5-2":
        for row in scores:
            print(f"control didáctico · {row['control']} · {row['first_complete']}/{row['documents']} "
                  f"· {row['critical_escapes']} escapes · {row['median_reduction']:.2%} · "
                  f"{'acepta' if row['accepted'] else 'detiene'}")
    else:
        for key, row in traces.items():
            print(f"simulación · {row['order']} · {key} · {row['retrievals']} recuperaciones → {row['destination']}")
        print("arquitectura propuesta · el conector descartado filtra después de recuperar")
    return result
