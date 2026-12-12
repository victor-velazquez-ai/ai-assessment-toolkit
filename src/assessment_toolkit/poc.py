"""Medición contractual sobre primeras salidas, liberación y tiempos activos."""
from datetime import date
from statistics import median

from .io import CASE, read_csv, read_json


def normalize(field, value):
    if value is None:
        return None
    clean = str(value).strip().upper()
    if field == "serial":
        return clean.replace(" ", "").replace("-", "")
    if field == "type":
        return "_".join(clean.split())
    if field == "unit":
        units = {"FAHRENHEIT": "F", "°F": "F", "F": "F", "CELSIUS": "C", "°C": "C", "C": "C"}
        return units.get(clean)
    try:
        return date.fromisoformat(clean).isoformat()
    except ValueError:
        return None


def reference_rows():
    contract = read_json(CASE / "poc/contract.json")
    references = read_json(CASE / "poc/reference.json")
    sample = read_json(CASE / "poc/sample.json")
    from .io import file_hash
    by_id = {row["id"]: row for row in sample}
    if len(by_id) != len(sample) or len(sample) != contract["scope"]["size"]:
        raise ValueError("Muestra incompleta o con documentos repetidos")
    if len({row["sha256"] for row in sample}) != len(sample):
        raise ValueError("La muestra contiene copias duplicadas")
    if set(by_id) != {row["id"] for row in references} or len(references) != len(sample):
        raise ValueError("La referencia no coincide con la muestra")
    for row in references:
        item = by_id[row["id"]]
        path = CASE / "poc" / item["file"]
        if file_hash(path) != item["sha256"]:
            raise ValueError("Documento de evaluación modificado")
        if set(row["page"]) != set(contract["required"]) or any(page != 1 for page in row["page"].values()):
            raise ValueError("Evidencia por página incompleta")
        if row["adjudicator"] != contract["service_reviewer"] or not row["reason"]:
            raise ValueError("Adjudicación sin atribución")
    return contract, references


def paired():
    raw = read_csv(CASE / "finance/paired-times.csv")
    rows = []
    for row in raw:
        row = {**row, **{k: float(row[k]) for k in (
            "manual_active", "assisted_active", "correction", "wait_separate",
            "intake", "read", "compare", "close",
        )}}
        if row["manual_active"] <= 0 or row["assisted_active"] <= 0 or row["correction"] < 0:
            raise ValueError("La pareja requiere una repetición válida")
        if abs(sum(row[k] for k in ("intake", "read", "compare", "close", "correction")) -
               row["assisted_active"]) > 0.00001:
            raise ValueError("Los componentes activos no concilian")
        rows.append(row)
    if len({row["id"] for row in rows}) != len(rows):
        raise ValueError("IDs duplicados en pares")
    return rows


def evaluate(contract, refs, records):
    keyed = {record["id"]: record for record in records}
    if set(keyed) != {ref["id"] for ref in refs} or len(keyed) != len(records):
        raise ValueError("Las mediciones no emparejan los mismos documentos")
    complete = escapes = held = 0
    reductions = []
    for ref in refs:
        record = keyed[ref["id"]]
        first, revision = record["first_normalized"], record["reviewed"]
        if set(first) != set(contract["required"]) or set(revision) != set(first):
            raise ValueError("Forma de la salida incompleta")
        complete += int(all(first[k] is not None and first[k] == ref["fields"][k] for k in first))
        if record["release"] == "release":
            escapes += sum(revision.get(k) != ref["fields"][k] for k in contract["critical"])
        elif record["release"] == "hold" and record["hold_reason"]:
            held += 1
        else:
            raise ValueError("No se puede determinar el estado de liberación")
        if (record["manual_active"] <= 0 or record["assisted_active"] <= 0
                or not 0 <= record["correction"] <= record["assisted_active"]):
            raise ValueError("Tiempo inválido: repetir la pareja antes de evaluar")
        reductions.append(1 - record["assisted_active"] / record["manual_active"])
    threshold = contract["thresholds"]
    reduction = median(reductions)
    checks = {"first_output": complete >= threshold["first_complete"],
              "critical_escapes": escapes <= threshold["critical_escapes"],
              "paired_time": reduction >= threshold["median_reduction"]}
    return {"documents": len(refs), "first_complete": complete, "critical_escapes": escapes,
            "median_reduction": reduction, "held": held, "checks": checks, "accepted": all(checks.values())}


def controls():
    contract, refs = reference_rows()
    timing = {row["id"]: row for row in paired()}
    if set(timing) != {ref["id"] for ref in refs}:
        raise ValueError("Pares fuera de la población congelada")
    results, traces = [], {}
    for key, spec in contract["controls"].items():
        records = []
        for i, ref in enumerate(refs):
            fields = ref["fields"]
            proposed, revised = fields.copy(), fields.copy()
            if i < spec["wrong_first"]:
                proposed[("expiry", "serial", "type")[i % 3]] = None
            hold = i == len(refs) - 1 and key != "first_output"
            if spec["escape"] and i == 0:
                revised["expiry"] = "2027-01-01" if fields["expiry"] != "2027-01-01" else "2027-02-01"
            row = timing[ref["id"]]
            records.append({
                "id": ref["id"], "first_normalized": proposed, "reference": fields, "reviewed": revised,
                "release": "hold" if hold else "release",
                "hold_reason": "Counter-signature still outstanding" if hold else "",
                "manual_active": row["manual_active"], "assisted_active": row["assisted_active"] * spec["time_factor"],
                "correction": row["correction"], "mode_first": row["mode_first"],
                "wait_separate": row["wait_separate"], "page": ref["page"],
            })
        score = evaluate(contract, refs, records)
        if score["accepted"] != spec["expected"]:
            raise ValueError(f"El control {key} no ejercitó su regla")
        traces[key] = records
        results.append({"control": key, "label": "control didáctico", "rule": spec["rule"],
                        "expected": spec["expected"], **score})
    return results, traces
