"""Sensibilidad de una palanca, escenarios y regresiones de alcance."""
from ..finance import data, field_at, project, sensitivity
from ..io import ART, file_hash, read_json, write_csv, write_json


def run(output, discovery_path=ART / "D2/discovery.json", model_path=ART / "D6/model.json", books=True):
    model = data(read_json(discovery_path))
    base = read_json(model_path)
    if base["discovery_sha256"] != file_hash(discovery_path):
        raise ValueError("D6 se generó a partir de otro descubrimiento")
    result = sensitivity(model)
    result["model_sha256"] = file_hash(model_path)
    if abs(base["financials"]["npv_usd"] - result["scenarios"]["Plan"]["npv_usd"]) > .01:
        raise ValueError("D6 y D7 difieren en el VAN de plan")
    write_json(output / "sensitivity.json", result)
    write_csv(output / "levers.csv", result["impacts"])
    write_csv(output / "grid.csv", result["grid"])
    write_csv(output / "scenarios.csv", [{"scenario": name, **row} for name, row in result["scenarios"].items()])
    flows, cases = [], []
    for name, scenario in model["scenarios"].items():
        series, scope = project(model, scenario)
        flows.extend(series)
        cases.extend(scope)
    write_csv(output / "scenario-flows.csv", flows)
    write_csv(output / "case_months.csv", cases)
    month = model["parameters"]["sensitivity"]["variant_field_month"]
    for label, own in [("program-ramp", False), ("field-ramp", True)]:
        series, scope = project(model, model["scenarios"]["Plan"], field_at(model, month, own_ramp=own))
        write_csv(output / f"month-{month}-{label}.csv", series)
        write_csv(output / f"month-{month}-{label}-cases.csv", scope)
    if books:
        from ..finance_book import build_workbook
        expected = build_workbook(model, "D7", output / "sensibilidad.xlsx")
        write_json(output / "office-expected.json", expected)
    for impact in result["impacts"]:
        print(f"{impact['lever']} · Δ VAN {impact['npv_delta_usd']:+,.2f} USD")
    for name, row in result["scenarios"].items():
        period = "sin cruce" if row["payback_months"] is None else f"{row['payback_months']:.2f} meses"
        print(f"{name} · VAN {row['npv_usd']:,.2f} USD · {period} · {'cumple' if row['passes'] else 'incumple'}")
    return result
