"""Fórmulas visibles de alcance, costos, flujos y métricas en Excel."""
from dataclasses import replace

from openpyxl.chart import LineChart, Reference
from openpyxl.chart.shapes import GraphicalProperties
from openpyxl.drawing.line import LineProperties
from openpyxl.utils import get_column_letter as col

from .books import MEASURE, RATE, USD, records, save, source, table, workbook
from .finance import DOCS, FIELD, field_at, project
from .io import CASE, ROOT, read_csv, read_json


def assumptions(book, model):
    params, prices = model["parameters"], model["prices"]
    page = table(book, "Assumptions", ["Input", "Value", "Provenance"], [
        ("Effective annual discount", params["annual_discount"], "FIN-RATE-27 | discount assumption"),
        ("Monthly discount", "=(1+B2)^(1/12)-1", "Effective annual rate converted to monthly rate"),
        ("Maximum simple payback", params["payback_limit"], "FIN-RATE-27 | months"),
        ("Engineering person-week USD", params["rates"]["engineering"], "FIN-BUILD-12"),
        ("Specialist person-week USD", params["rates"]["specialist"], "FIN-BUILD-12"),
        ("Uncached input USD per million", prices["input"], prices["source_id"]),
        ("Output USD per million", prices["output"], prices["source_id"]),
        ("Fixed run start month", params["fixed"]["start"], "FIN-RUN-03"),
        ("Annual support USD", params["fixed"]["support"], "FIN-RUN-03"),
        ("Annual infrastructure USD", params["fixed"]["infrastructure"], "FIN-RUN-03"),
        ("Annual evaluation and security USD", params["fixed"]["evaluation_and_security"], "FIN-RUN-03"),
        ("Annual licenses and maintenance USD", params["fixed"]["licenses_and_maintenance"], "FIN-RUN-03"),
        ("Monthly fixed run USD", "=SUM(B10:B13)/12", "FIN-RUN-03"),
        ("POC inference reserve USD", params["poc_reserve"], "POC-EAST-261130-v1"),
    ])
    for row in range(2, 16):
        source(page, f"B{row}", str(page[f"C{row}"].value))
    page["B2"].number_format = page["B3"].number_format = RATE
    table(book, "Build", ["Phase", "Engineering weeks", "Specialist weeks", "Preparation USD", "Cost USD"], [
        (item["phase"], item["engineering"], item["specialist"], item["preparation"],
         f"=B{i}*Assumptions!$B$5+C{i}*Assumptions!$B$6+D{i}")
        for i, item in enumerate(model["build"], 2)
    ] + [("Total", None, None, None, "=SUM(E2:E4)")], {4: USD, 5: USD})
    records(book, "Provenance", read_csv(CASE / "finance/provenance.csv"))
    records(book, "Price reference", [prices])
    records(book, "Scope registry", model["scopes"])
    times = read_csv(CASE / "finance/paired-times.csv")
    table(book, "Paired time", ["Document", "Format", "Manual active", "Assisted active", "Correction",
                                "Wait excluded", "First mode", "Minutes saved", "Reduction"], [
        (row["id"], row["format"], float(row["manual_active"]), float(row["assisted_active"]),
         float(row["correction"]), float(row["wait_separate"]), row["mode_first"], f"=C{i}-D{i}", f"=1-D{i}/C{i}")
        for i, row in enumerate(times, 2)
    ], {9: RATE})
    table(book, "Document mix", ["Format", "Monthly packets", "Manual minutes", "Net minutes", "Weighted net"], [
        (key, count, f'=AVERAGEIF(\'Paired time\'!$B$2:$B$121,A{i},\'Paired time\'!$C$2:$C$121)',
         f'=AVERAGEIF(\'Paired time\'!$B$2:$B$121,A{i},\'Paired time\'!$H$2:$H$121)', f"=B{i}*D{i}")
        for i, (key, count) in enumerate(params["documents"]["mix"].items(), 2)
    ] + [("Weighted net minutes per document", "=SUM(B2:B3)", None, "=SUM(E2:E3)/B4", None)],
        {3: MEASURE, 4: MEASURE, 5: MEASURE})
    field_manual = read_json(CASE / "operations.json")["sources"]["field_estimate"]["minutes_per_order"]
    offer = []
    for i, item in enumerate(model["cases"], 2):
        config = params["documents"] if item.key == DOCS else params["field"] if item.key == FIELD else {}
        minutes = "='Document mix'!$D$4" if item.key == DOCS else "=\'Today and POC\'!B4*\'Today and POC\'!B5" if item.key == FIELD else 0
        shadow = (*item.shadow, 0, 0)[:2]
        offer.append((item.key, item.universe, item.population, item.permission_month, item.cash_month, minutes,
                      item.share, item.cap, item.rate, *shadow, config.get("calls", 0),
                      config.get("input_tokens", 0), config.get("output_tokens", 0),
                      f"=L{i}*(M{i}*Assumptions!$B$7+N{i}*Assumptions!$B$8)/1000000", item.source))
    table(book, "Coverage inputs", ["Case", "Universe", "Potential active monthly", "Permit month", "First cash month",
                   "Net minutes per case", "Contract share", "Annual cap hours", "Marginal USD per hour",
                   "Parallel month 1", "Parallel month 2", "Calls per case", "Input units", "Output units",
                   "Inference USD per case", "Evidence"], offer, {7: RATE, 9: USD, 15: MEASURE})
    portal = model["portal"]
    table(book, "Portal cohort", ["Cohort", "Valid requests", "Resolved without ticket", "Rate"], [
        (row["cohort"], row["valid_requests"], row["resolved_without_ticket"], f"=C{i}/B{i}")
        for i, row in enumerate(portal, 2)
    ], {4: RATE})
    baseline = model["baseline"]
    table(book, "Today and POC", ["Quantity", "Value", "Provenance"], [
        ("Annual field orders", "='Coverage inputs'!B3*12", "OPS-CLOSE-261101"),
        ("Annual conditionally covered field orders", "='Coverage inputs'!C3*12", "OPS-CLOSE-261101"),
        ("Manual minutes per order", field_manual, "S2-0202"),
        ("Hypothesized field net share", params["field"]["effectiveness"], "FIN-FIELD-38"),
        ("Loaded rate for field USD per hour", params["field"]["loaded_rate"], "FIN-FIELD-38"),
        ("Loaded field total USD", "=B2*B4/60*B6", "Loaded cost, not contracted cash"),
        ("Loaded field addressable USD", "=B3*B4/60*B6", "Covered order active cost"),
        ("Loaded rate for documents USD per hour", params["documents"]["loaded_rate"], "FIN-EAST-41"),
        ("Loaded document addressable USD", "=SUMPRODUCT('Document mix'!B2:B3,'Document mix'!C2:C3)*12/60*B9",
         "Entire document universe mix remains pending"),
        ("Loaded document total USD", None, "Unobserved format mix outside first scope"),
        ("Portal allocated cost USD", baseline["portal_allocated_cost"], "AP-2611-1842 · channel allocation pending"),
        ("Portal comparable period and population", False, "Channel schedule pending"),
        ("Portal USD per query", '=IF(AND(ISNUMBER(B12),B13),B12/SUM(\'Portal cohort\'!B2:B3),"")',
         "Matched period and only the attributed portal population"),
        ("Portal cash USD", baseline["portal_cash"], "Contract terms cannot identify avoidable spend"),
        ("POC construction USD", "=Build!E2", "FIN-BUILD-12"),
        ("POC expected inference USD", "=SUM('Coverage inputs'!J2:K2)*'Coverage inputs'!O2", "PUBLIC-RATE-20261212"),
        ("POC maximum spend USD", "=B16+Assumptions!B15", "Separate approval from results acceptance"),
        ("POC cash benefit USD", 0, "Parallel mode"),
        ("New revenue USD", 0, "No identified cash basis"),
        ("Monetized risk USD", 0, "No identified cash basis"),
        ("Paired active minutes saved", "=SUM('Paired time'!H2:H121)", "ELT-261130"),
        ("Median paired reduction", "=MEDIAN('Paired time'!I2:I121)", "ELT-261130"),
    ])


def controls(model, demo):
    plan = model["scenarios"]["Plan"]
    rules = model["parameters"]["sensitivity"]
    month = rules["variant_field_month"]
    tests = [(name, value, model["cases"]) for name, value in model["scenarios"].items()]
    tests += [("M25 Program ramp", plan, field_at(model, month)),
              ("M25 Field ramp", plan, field_at(model, month, own_ramp=True))]
    if demo == "D7":
        factor = 1 + rules["relative"]
        tests += [("Build lever", replace(plan, build=factor), model["cases"]),
                  ("Run lever", replace(plan, fixed=factor), model["cases"]),
                  ("Adoption lever", replace(plan, adoption=[min(1, val * factor) for val in plan.adoption]), model["cases"]),
                  ("Effectiveness lever", replace(plan, effectiveness=factor), model["cases"]),
                  ("Field delay M9", plan, field_at(model, rules["field_delay_month"])),
                  ("Field no permit", plan, field_at(model, None)),
                  ("Universe only", plan, tuple(replace(row, universe=row.universe + 173) for row in model["cases"]))]
        tests += [(f"Grid {i}{j}", replace(plan, build=build, effectiveness=effect), model["cases"])
                  for i, build in enumerate(rules["build_grid"], 1)
                  for j, effect in enumerate(rules["effectiveness_grid"], 1)]
    return tests


def case_projection(book, label, model, scenario, candidates, scenario_row):
    case_name = label + " cases"
    rows = []
    for input_row, item in enumerate(candidates, 2):
        term = f"'Coverage inputs'!$"
        for month in range(1, model["parameters"]["horizon_months"] + 1):
            i = len(rows) + 2
            prev = i - 1
            control = f"'Scenario factors'!$"
            scenario_factor = f"{control}E${scenario_row}"
            permit, cash = (f"{term}{letter}${input_row}" for letter in ("D", "E"))
            population = f"{term}C${input_row}"
            if item.key == FIELD and item.permission_month != model["cases"][1].permission_month:
                permit = f"{control}H${scenario_row}"
                cash = f"{control}I${scenario_row}"
            start = (f"1+INT((B{i}-{control}J${scenario_row})/12)" if item.ramp_origin
                     else f"1+INT((B{i}-1)/12)")
            rows.append((
                item.key, month,
                f"=IF(B{i}=1,{term}J${input_row},IF(B{i}=2,{term}K${input_row},0))",
                f'=IF(AND(ISNUMBER({permit}),B{i}>={permit}),{population},0)',
                f"=C{i}+D{i}", f"=E{i}",
                f"=IF(D{i}>0,INDEX('Scenario factors'!$B${scenario_row}:$D${scenario_row},1,{start}),0)",
                f"=D{i}*G{i}", f"={term}F${input_row}", f"=H{i}*I{i}*{scenario_factor}/60",
                f"={term}G${input_row}", f"={term}H${input_row}",
                f"=IF(MOD(B{i}-1,12)=0,L{i},O{prev})",
                f'=IF(AND(ISNUMBER({cash}),B{i}>={cash},D{i}>0),MIN(J{i}*K{i},M{i}),0)',
                f"=MAX(0,M{i}-N{i})", f"=J{i}-N{i}", f"={term}I${input_row}",
                f"=(C{i}+H{i})*{term}O${input_row}", f"=N{i}*Q{i}", item.source,
            ))
    table(book, case_name, ["Case", "Month", "Parallel", "Active operation", "Authorized population", "Active population",
                            "Adoption", "Adopted cases", "Net minutes per case", "Net hours", "Contract share",
                            "Annual cap", "Cap before", "Avoidable hours", "Cap remaining", "Capacity hours",
                            "Marginal USD per hour", "Inference USD", "Cash benefit USD", "Source"], rows,
          {7: RATE, 11: RATE, 17: USD, 18: MEASURE, 19: USD})
    return case_name


def flows_sheet(book, name, case_sheet, scenario_row):
    rows = []
    for month in range(37):
        i, prev = month + 2, month + 1
        rows.append((
            month, 0 if month == 0 else f"=SUMIF('{case_sheet}'!$B$2:$B$325,A{i},'{case_sheet}'!$S$2:$S$325)",
            f"=Build!$E$5*'Scenario factors'!F{scenario_row}" if month == 0 else 0,
            f"=IF(A{i}>=Assumptions!$B$9,Assumptions!$B$14*'Scenario factors'!G{scenario_row},0)",
            0 if month == 0 else f"=SUMIF('{case_sheet}'!$B$2:$B$325,A{i},'{case_sheet}'!$R$2:$R$325)",
            f"=SUM(C{i}:E{i})", f"=B{i}-F{i}", f"=G{i}" if month == 0 else f"=H{prev}+G{i}",
            None if month == 0 else f'=IF(AND(H{prev}<0,H{i}>=0),A{i}-1-H{prev}/G{i},"")',
            f"=SIGN(G{i})" if month == 0 else f"=IF(G{i}=0,J{prev},SIGN(G{i}))",
            0 if month == 0 else f"=--AND(J{prev}<>0,J{i}<>0,J{prev}<>J{i})",
        ))
    table(book, name, ["Month", "Cash benefit", "Build", "Fixed run", "Inference", "Total cost", "Net flow",
                       "Cumulative cash", "Simple payback crossing", "Last flow sign", "Sign change"],
          rows, {index: USD for index in range(2, 9)})


def chart(book, demo):
    spec = read_json(ROOT / "cases/charts.json")[demo]
    brands = ["167D73", "BC6B21", "9F3F4C"]
    page = table(book, spec["sheet"], ["Month", *spec["series"]], [
        [month, *[f"='{name} flows'!H{month + 2}" for name in spec["series"]]] for month in range(37)
    ])
    visual = LineChart()
    visual.title = spec["title"]
    visual.varyColors = False
    visual.height, visual.width = 13, 24
    visual.x_axis.delete = visual.y_axis.delete = False
    visual.y_axis.numFmt = '"$"#,##0;[Red]-"$"#,##0'
    visual.y_axis.tickLblPos = "nextTo"
    visual.x_axis.tickLblPos = "low"
    visual.x_axis.tickLblSkip = 6
    visual.x_axis.tickMarkSkip = 6
    visual.x_axis.majorTickMark = visual.y_axis.majorTickMark = "out"
    visual.y_axis.majorGridlines.spPr = GraphicalProperties(
        ln=LineProperties(solidFill="D9E3E5", w=12000)
    )
    if len(spec["series"]) == 1:
        visual.legend = None
    else:
        visual.legend.position = "r"
        visual.legend.overlay = False
    visual.add_data(Reference(page, min_col=2, max_col=len(spec["series"]) + 1, min_row=1, max_row=38),
                    titles_from_data=True)
    visual.set_categories(Reference(page, min_col=1, min_row=2, max_row=38))
    for series, color in zip(visual.series, brands):
        series.graphicalProperties.line.solidFill = color
        series.graphicalProperties.line.width = 30000
    page.add_chart(visual, "F2")


def build_workbook(model, demo, path):
    from .finance import metrics
    book = workbook()
    assumptions(book, model)
    specs = controls(model, demo)
    table(book, "Scenario factors", ["Scenario", "Program year 1", "Program year 2", "Program year 3",
                                     "Effectiveness", "Construction", "Fixed operations", "Field permit",
                                     "Field first cash", "Field ramp origin"], [
        (name, *scenario.adoption, scenario.effectiveness, scenario.build, scenario.fixed,
         cases[1].permission_month, cases[1].cash_month, cases[1].ramp_origin)
        for name, scenario, cases in specs
    ], {2: RATE, 3: RATE, 4: RATE})
    lines, expected = [], {"cells": {}, "chart": read_json(ROOT / "cases/charts.json")[demo]}
    expected["cells"]["Today and POC"] = {
        "B7": model["baseline"]["field_total"], "B8": model["baseline"]["field_addressable"],
        "B10": model["baseline"]["document_addressable"], "B11": None, "B14": None,
        "B15": 0, "B16": model["poc"]["construction"], "B17": model["poc"]["inference_expected"],
        "B18": model["poc"]["spending_cap"], "B19": 0, "B22": model["timing"]["saved_total"],
        "B23": model["timing"]["median_reduction"],
    }
    expected["cells"]["Document mix"] = {"D4": model["timing"]["minutes"]}
    expected["cells"]["Build"] = {"E5": sum(item["cost"] for item in model["build"]),
                                  **{f"E{i}": item["cost"] for i, item in enumerate(model["build"], 2)}}
    expected["cells"]["Portal cohort"] = {f"D{i}": row["rate"] for i, row in enumerate(model["portal"], 2)}
    expected["cells"]["Metrics"] = {}
    for i, (name, scenario, candidates) in enumerate(specs, 2):
        per_case = case_projection(book, name, model, scenario, candidates, i)
        per_month = name + " flows"
        flows_sheet(book, per_month, per_case, i)
        scope = f"'{per_month}'!"
        lines.append((name, f"={scope}G2+NPV(Assumptions!$B$3,{scope}G3:G38)",
                      f'=IF(COUNT({scope}I3:I38)=0,"No crossing",MIN({scope}I3:I38))',
                      f"=(SUM({scope}B2:B38)-SUM({scope}F2:F38))/SUM({scope}F2:F38)",
                      f'=IF(SUM({scope}K2:K38)=1,IFERROR((1+IRR({scope}G2:G38))^12-1,"Not interpretable"),"Not interpretable")',
                      f"=SUM({scope}B2:B38)", f"=SUM({scope}F2:F38)", f"={scope}H38",
                      f"=AND(B{i}>=0,ISNUMBER(C{i}),C{i}<=Assumptions!$B$4)"))
        flows, cases = project(model, scenario, candidates)
        score = metrics(model, flows)
        values = [*score.values()]
        values[1] = "No crossing" if values[1] is None else values[1]
        values[3] = "Not interpretable" if values[3] is None else values[3]
        expected["cells"]["Metrics"].update({f"{col(j)}{i}": value for j, value in enumerate(values, 2)})
        expected["cells"][per_month] = {
            f"{col(j)}{row_index}": row[key] for row_index, row in enumerate(flows, 2)
            for j, key in enumerate(("cash_benefit", "build", "fixed_run", "inference", "total_cost",
                                     "net_flow", "accumulated"), 2)
        }
        group = {(row["case_id"], row["month"]): row for row in cases}
        expected["cells"][per_case] = {}
        names = {3: "parallel_processed", 5: "authorized_population", 6: "active_population",
                 7: "adopted_fraction", 8: "adopted_cases", 9: "net_minutes_per_case", 10: "net_hours",
                 14: "avoidable_hours", 15: "cap_remaining_hours", 16: "capacity_hours",
                 18: "inference_cost", 19: "cash_benefit"}
        row_index = 2
        for candidate in candidates:
            for month in range(1, 37):
                row = group[(candidate.key, month)]
                expected["cells"][per_case].update({f"{col(j)}{row_index}": row[key] for j, key in names.items()})
                row_index += 1
        if name not in {"Plan", "Low", "Stress", "M25 Field ramp", "M25 Program ramp"}:
            book[per_case].sheet_state = book[per_month].sheet_state = "hidden"
    sheet = table(book, "Metrics", ["Scenario", "NPV USD", "Simple payback months", "Nominal net ROI",
                                    "Annualized IRR", "Benefits USD", "Costs USD", "Ending cash USD", "Meets both"],
                  lines, {2: USD, 4: RATE, 5: RATE, 6: USD, 7: USD, 8: USD})
    book.active = sheet
    if demo == "D7":
        rows = {name: i for i, (name, *_rest) in enumerate(specs, 2)}
        table(book, "One lever", ["Lever", "Relative change", "NPV change USD"], [
            (name, model["parameters"]["sensitivity"]["relative"], f"=Metrics!B{rows[name]}-Metrics!$B$2")
            for name in ("Build lever", "Run lever", "Adoption lever", "Effectiveness lever")
        ], {2: RATE, 3: USD})
        rules = model["parameters"]["sensitivity"]
        table(book, "NPV grid", ["Construction / effectiveness", *rules["effectiveness_grid"]], [
            [value, *(f"=Metrics!B{rows[f'Grid {i}{j}']}" for j in range(1, 4))]
            for i, value in enumerate(rules["build_grid"], 1)
        ], {2: USD, 3: USD, 4: USD})
    chart(book, demo)
    save(book, path)
    return expected
