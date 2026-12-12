"""Madurez observada, permisos por acción y próximos experimentos."""
from __future__ import annotations

from copy import deepcopy

from ..case import verify_frozen
from ..io import CASE, read_json, write_csv, write_json, write_text
from ..report import FONT, literal


def actions(evidence):
    return {
        "shadow": bool(evidence["sample"]),
        "supervised_write": bool(evidence["sample"] and evidence["reversal"] and evidence["write_owner"]),
        "operate": bool(evidence["sample"] and evidence["reversal"] and evidence["write_owner"]
                        and evidence["on_call"] and evidence["alarm"] and evidence["backup"]),
    }


def make_book(output, assets, dimensions, inventory):
    from openpyxl.formatting.rule import ColorScaleRule
    from ..books import records, save, table, workbook
    book = workbook()
    page = table(book, "Observed readiness", ["Asset and action scope", *dimensions, "Mean level",
                 "Shadow allowed", "Supervised write allowed", "Operate allowed", "Evidence pending"], [
        (asset["asset"], *asset["levels"], f'=IF(COUNT(B{i}:E{i}),AVERAGE(B{i}:E{i}),"")',
         f'=LEN(\'Permission evidence\'!B{i})>0',
         f'=AND(G{i},LEN(\'Permission evidence\'!C{i})>0,LEN(\'Permission evidence\'!D{i})>0)',
         f'=AND(H{i},LEN(\'Permission evidence\'!E{i})>0,LEN(\'Permission evidence\'!F{i})>0,LEN(\'Permission evidence\'!G{i})>0)',
         asset["pending"]) for i, asset in enumerate(assets, 2)
    ])
    page.conditional_formatting.add("B2:E5", ColorScaleRule(
        start_type="num", start_value=0, start_color="F3D7C9",
        mid_type="num", mid_value=2, mid_color="F4EACD",
        end_type="num", end_value=4, end_color="75C5AF"))
    table(book, "Permission evidence", ["Scope", "Sample", "Reversal", "Write owner", "On call", "Alarm", "Backup"],
          [(a["asset"], *a["permission"].values()) for a in assets])
    table(book, "Level evidence", ["Operating scope", "Dimension", "Observation", "Source", "One-level change"], [
        (a["asset"], dimension, *row) for a in assets for dimension, row in zip(dimensions, a["observations"])
    ])
    table(book, "Action register", ["Observed level", "Permission for next step", "Evidence pending"], [
        ("/".join(str(v) if v is not None else "pending" for v in a["levels"]),
         a["asset"] + (" / read in parallel" if a["actions"]["shadow"] else " / remain manual"),
         a["pending"]) for a in assets
    ])
    records(book, "Inventory and follow-up", inventory)
    save(book, output / "preparacion.xlsx")


def map_source(assets, dimensions):
    palette = ["#f3d7c9", "#f4dfc6", "#f4eacd", "#b7dace", "#75c5af"]
    cells = ['[Scope]', *[f"[{title}]" for title in dimensions], "[Shadow access]"]
    for asset in assets:
        cells.append("[" + literal(asset["asset"]) + "]")
        for number in asset["levels"]:
            cells.append("[Pending]" if number is None else
                         f'table.cell(fill: rgb("{palette[number]}"))[{number}]')
        cells.append("[Allowed]" if asset["actions"]["shadow"] else "[Denied]")
    return (
        '#set page(width: 10in, height: auto, margin: 0.5in)\n'
        f'#set text(font: {FONT}, fill: rgb("#142e43"), size: 12pt)\n'
        '= Readiness and permission\n'
        'East intake, field manuals and authenticated portal · observed 2026-11-27\n\n'
        '#table(columns: (2.9fr, 1fr, 1fr, 1fr, 1.2fr, 1.3fr), inset: 8pt, stroke: white, '
        + ", ".join(cells) + ')\n\n'
        'IT authorizes shadow access for the East POC family and its 120 frozen documents.\n'
    )


def run(output, view="asm-4-1", books=True):
    verify_frozen()
    fixture = read_json(CASE / "readiness.json")
    assets = fixture["assets"]
    for asset in assets:
        asset["actions"] = actions(asset["permission"])
    denied = assets[0]
    scored = deepcopy(denied)
    scored["levels"][2] = 4
    grant = {**denied["permission"], "sample": "SIM-AUTH-2ND-FAMILY"}
    write_no_reversal = {**grant, "write_owner": "Imani Celwick"}
    operate_no_guard = {**write_no_reversal, "reversal": "REV-2", "alarm": "PAGE-2", "backup": "Service"}
    controls = {
        "only_maturity_changes": actions(scored["permission"]),
        "specific_simulated_sample_grant": actions(grant),
        "write_without_reversal": actions(write_no_reversal),
        "operation_without_on_call": actions(operate_no_guard),
    }
    if (denied["actions"] != controls["only_maturity_changes"] or denied["actions"]["shadow"]
        or not controls["specific_simulated_sample_grant"]["shadow"]
        or controls["write_without_reversal"]["supervised_write"]
        or controls["operation_without_on_call"]["operate"]):
        raise ValueError("Los controles de permiso no ejercitaron sus condiciones")
    fixture["controls"] = controls
    write_json(output / "readiness.json", fixture)
    write_csv(output / "inventory.csv", fixture["inventory"])
    write_text(output / "mapa.typ", map_source(assets, fixture["dimensions"]))
    if books:
        make_book(output, assets, fixture["dimensions"], fixture["inventory"])
    if view == "asm-4-2":
        for row in fixture["inventory"]:
            print(f"{row['flow']} · {row['owner']} · {row['due']} · {row['evidence']}")
    else:
        print("Segunda familia · madurez 4/4/3/4 · lectura en sombra denegada")
        print("Primera familia · autorización limitada a 120 documentos de evaluación")
        print("Controles · madurez no concede acceso · sin reversión no se escribe · sin guardia no se opera")
    return fixture
