"""Línea base y proyección de caja a 36 meses."""
from ..finance import data, metrics, project
from ..io import ART, file_hash, read_json, write_csv, write_json


def run(output, discovery_path=ART / "D2/discovery.json", view="asm-6-2", books=True):
    discovery = read_json(discovery_path)
    model = data(discovery)
    scenario = model["scenarios"]["Plan"]
    flows, cases = project(model, scenario)
    result = {
        "scenario": "Plan", "units": "USD nominal, month-end",
        "ramp": "ramp by program year", "discovery_sha256": file_hash(discovery_path),
        "financials": metrics(model, flows), "build": model["build"], "poc": model["poc"],
        "baseline": model["baseline"], "portal": model["portal"], "timing": model["timing"],
        "teaching_example": model["estimator_example"], "price": model["prices"],
        "month_25_cumulative": flows[25]["accumulated"], "month_26_cumulative": flows[26]["accumulated"],
        "discount_annual": model["parameters"]["annual_discount"],
    }
    write_json(output / "model.json", result)
    write_csv(output / "flows.csv", flows)
    write_csv(output / "case_months.csv", cases)
    write_csv(output / "scopes.csv", model["scopes"])
    write_csv(output / "build_cost.csv", model["build"])
    write_csv(output / "portal_cohorts.csv", model["portal"])
    if books:
        from ..finance_book import build_workbook
        expected = build_workbook(model, "D6", output / "inversion.xlsx")
        write_json(output / "office-expected.json", expected)
    if view == "asm-1-1":
        example = result["teaching_example"]
        print(f"{example['monthly_hours']} h/mes × US${example['rate']}/h = "
              f"US${example['monthly_value']:,}/mes · US${example['annual_value']:,}/año")
    elif view == "asm-6-1":
        for key in ("field_total", "field_addressable", "document_addressable"):
            print(f"{key} · US${result['baseline'][key]:,.2f}")
        print("Portal · costo unitario pendiente · caja US$0")
    else:
        for i in (25, 26):
            print(f"Mes {i} · saldo acumulado US${flows[i]['accumulated']:,.2f}")
        print(f"Recuperación simple · {result['financials']['payback_months']:.2f} meses")
        print(f"Prueba documental · tope US${result['poc']['spending_cap']:,.2f} · caja US$0")
    return result
