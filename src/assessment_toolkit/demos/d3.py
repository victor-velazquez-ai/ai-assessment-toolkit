"""Prioridad de negocio, autonomía y flujo de garantía con reglas."""
from __future__ import annotations

from copy import deepcopy

from ..case import verify_frozen
from ..io import ART, CASE, file_hash, read_json, write_csv, write_json
from .. import warranty


def route(row):
    if row["step_selection"]:
        return "Agent"
    return "Assistive AI" if row["variable_input"] else "Rules"


def run(output, discovery_path=ART / "D2/discovery.json", view="asm-3-1", books=True):
    verify_frozen()
    baseline = read_json(discovery_path)
    manifest = read_json(CASE / "priorities.json")
    weights = manifest["weights"]
    scope = {row["case_id"]: row for row in read_json(CASE / "case-scopes.json")}
    if scope["field_diagnosis"]["universe"] != baseline["eligible_orders"]:
        raise ValueError("D2 y el catálogo tienen poblaciones distintas")
    rows = []
    for record in manifest["decisions"]:
        dimensions = [record[name] for name in weights]
        if any(value not in manifest["scale"] for value in dimensions):
            raise ValueError("Puntuación fuera de escala")
        rows.append({**record, "score": sum(record[name] * weight for name, weight in weights.items())})
    rows.sort(key=lambda row: (-row["score"], -row["evidence"], -row["value"], row["case_id"]))
    for rank, row in enumerate(rows, 1):
        row["rank"] = rank
    pending = [row for key, row in scope.items() if key not in {r["case_id"] for r in rows}]
    routes = [{"case_id": key, **row, "route": route(row)} for key, row in manifest["routing"].items()]
    field = next(row for row in rows if row["case_id"] == "field_diagnosis")
    controls = []
    technical = manifest["routing"]["field_diagnosis"]
    for select in (False, True):
        candidate = {**deepcopy(technical), "step_selection": select}
        controls.append({
            **candidate, "route": route(candidate), "score": field["score"], "rank": field["rank"],
            "eligible_orders": baseline["eligible_orders"],
        })
    if {key: value for key, value in controls[0].items() if key not in {"route", "step_selection"}} != {
        key: value for key, value in controls[1].items() if key not in {"route", "step_selection"}
    }:
        raise ValueError("La variante alteró la prioridad, el permiso o la caja")
    plan = read_json(CASE / "warranty/period.json")
    batches, items, attempts, retry = warranty.build()
    before = warranty.measure(batches, items, attempts, plan["close"])
    after = warranty.measure(batches, items, attempts + [retry, retry], plan["close"])
    if before != after:
        raise ValueError("Un reintento posterior cambió el corte")
    trace = warranty.replay([row for row in attempts if row["item_id"].startswith(plan["showcase"])]
                            + [retry, retry])
    if [row["outcome"] for row in trace] != [
        "isolated_for_existing_approval", "isolated_for_existing_approval",
        "released_to_existing_workflow", "released_to_existing_workflow", "duplicate_attempt_ignored"
    ]:
        raise ValueError("El lote no conservó la liberación y el aislamiento")
    result = {"priorities": rows, "pending": pending, "votes": manifest["votes"],
              "routes": routes, "routing_control": controls, "warranty": before,
              "trace": trace, "date": manifest["date"], "discovery_sha256": file_hash(discovery_path)}
    catalog_path = ART / "D1/reviewed-catalog.json"
    if catalog_path.is_file():
        catalog = read_json(catalog_path)
        result["reviewed_catalog"] = {"version": catalog["version"], "sha256": file_hash(catalog_path),
                                      "evidence": catalog["rows"]}
    else:
        result["catalog_origin"] = "Course-authored case sources; D1 review pending"
    write_json(output / "priorities.json", result)
    write_csv(output / "priority_ranking.csv", rows)
    write_csv(output / "warranty_batches.csv", batches)
    write_csv(output / "warranty_items.csv", items)
    write_csv(output / "warranty_attempts.csv", attempts + [retry])
    write_csv(output / "warranty_trace.csv", trace)
    if books:
        make_book(output, rows, pending, manifest, routes, controls, before, trace)
    if view == "asm-3-2":
        print(f"Garantía · {before['invalid_items']}/{before['unique_items']} ítems inválidos · "
              f"{before['affected_batches']}/{before['received_batches']} lotes afectados")
        for row in trace:
            print(f"{row['attempt_id']} · {row['outcome']}")
        print(f"Autonomía · {controls[0]['route']} → {controls[1]['route']} · "
              f"puntuación {field['score']} y caja {controls[1]['annual_cash_usd']} sin cambio")
    else:
        for vote in manifest["votes"]:
            print(f"{vote['person']} · {vote['value']}/{vote['evidence']}/{vote['feasibility']} · {vote['source']}")
        for row in rows:
            print(f"{row['rank']}. {row['case_id']} · {row['score']}/24 · {row['decision']}")
    return result


def make_book(output, rows, pending, manifest, routes, controls, warranty_result, trace):
    from ..books import table, records, save, workbook
    book = workbook()
    table(book, "Weights", ["Value", "Evidence", "Feasibility"], [manifest["weights"].values()])
    ranking = [
        (row["case_id"], row["value"], row["evidence"], row["feasibility"],
         f"=B{i}*Weights!$A$2+C{i}*Weights!$B$2+D{i}*Weights!$C$2",
         f'=1+COUNTIF($E$2:$E$5,">"&E{i})+COUNTIFS($E$2:$E$5,E{i},$C$2:$C$5,">"&C{i})'
         f'+COUNTIFS($E$2:$E$5,E{i},$C$2:$C$5,C{i},$B$2:$B$5,">"&B{i})'
         f'+COUNTIFS($E$2:$E$5,E{i},$C$2:$C$5,C{i},$B$2:$B$5,B{i},$A$2:$A$5,"<"&A{i})',
         row["decision"], row["source"], row["person"], row["reason"], manifest["date"])
        for i, row in enumerate(rows, 2)
    ]
    ranking.extend((row["case_id"], None, None, None, None, None, "Not scored",
                    row["condition"], row["owner"], None, None) for row in pending)
    table(book, "Business priority", ["Case", "Value", "Evidence", "Feasibility", "Score", "Rank",
                                      "Decision", "Source", "Owner", "Reason", "Decision date"], ranking)
    records(book, "Votes", manifest["votes"])
    table(book, "Technical route", ["Case", "Variable input", "Step selection", "Route"], [
        (row["case_id"], row["variable_input"], row["step_selection"],
         f'=IF(C{i},"Agent",IF(B{i},"Assistive AI","Rules"))')
        for i, row in enumerate(routes, 2)
    ])
    table(book, "Autonomy control", ["Variable input", "Step selection", "Route", "Score", "Rank",
                                     "Permission", "Annual cash USD", "Eligible orders"], [
        (row["variable_input"], row["step_selection"], f'=IF(B{i},"Agent",IF(A{i},"Assistive AI","Rules"))',
         row["score"], row["rank"], row["permission"], row["annual_cash_usd"], row["eligible_orders"])
        for i, row in enumerate(controls, 2)
    ])
    table(book, "Warranty", ["Invalid items", "Unique items", "Affected batches", "Received batches",
                              "Invalid item rate", "Affected batch rate"], [[
        warranty_result["invalid_items"], warranty_result["unique_items"],
        warranty_result["affected_batches"], warranty_result["received_batches"], "=A2/B2", "=C2/D2"
    ]])
    records(book, "Attempt trace", trace)
    save(book, output / "prioridades.xlsx")
