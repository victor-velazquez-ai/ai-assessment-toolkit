"""Modelo de caja independiente del libro, con unidades y alcance explícitos."""
from __future__ import annotations

from dataclasses import dataclass, replace
from math import isclose
from statistics import mean, median

from .case import verify_frozen
from .io import CASE, read_json
from .poc import paired

DOCS = "document_capture"
FIELD = "field_diagnosis"


@dataclass(frozen=True)
class Candidate:
    key: str
    universe: int
    population: int
    permission_month: int | None = None
    cash_month: int | None = None
    minutes: float = 0
    share: float = 0
    cap: float = 0
    rate: float = 0
    inference: float = 0
    shadow: tuple[int, ...] = ()
    ramp_origin: int | None = None
    source: str = ""


@dataclass(frozen=True)
class Scenario:
    name: str
    adoption: tuple
    effectiveness: float
    build: float
    fixed: float


def document_time(mix):
    rows = paired()
    if set(mix) != {row["format"] for row in rows} or any(count <= 0 for count in mix.values()):
        raise ValueError("La mezcla y los pares deben cubrir los mismos formatos")
    savings = {name: mean(row["manual_active"] - row["assisted_active"]
                         for row in rows if row["format"] == name) for name in mix}
    manual = {name: mean(row["manual_active"] for row in rows if row["format"] == name) for name in mix}
    return {
        "minutes": sum(savings[name] * count for name, count in mix.items()) / sum(mix.values()),
        "manual_hours_month": sum(manual[name] * count for name, count in mix.items()) / 60,
        "pairs": len(rows),
        "saved_total": sum(row["manual_active"] - row["assisted_active"] for row in rows),
        "median_reduction": median(1 - row["assisted_active"] / row["manual_active"] for row in rows),
        "correction_minutes": sum(row["correction"] for row in rows),
    }


def data(discovery):
    verify_frozen()
    if discovery["unit"] != "distinct closed order":
        raise ValueError("El modelo de campo exige órdenes distintas cerradas")
    parameters = read_json(CASE / "finance/inputs.json")
    prices = read_json(CASE / "finance/prices.json")
    operations = read_json(CASE / "operations.json")["sources"]
    scopes = read_json(CASE / "case-scopes.json")
    groups = {row["case_id"]: row for row in scopes}
    if discovery["eligible_orders"] != groups[FIELD]["universe"]:
        raise ValueError("El universo de campo no concilia con el alcance")
    if discovery["conditionally_covered_orders"] / 12 != groups[FIELD]["conditional_monthly"]:
        raise ValueError("La cobertura mensual de campo no concilia")
    if sum(row["valid_requests"] for row in discovery["portal"]) != groups["order_status"]["universe"]:
        raise ValueError("El universo del portal no concilia")
    timing = document_time(parameters["documents"]["mix"])
    if (sum(parameters["documents"]["mix"].values()) != groups[DOCS]["conditional_monthly"]
        or sum(parameters["documents"]["parallel"]) != groups[DOCS]["authorized"]
        or timing["pairs"] != groups[DOCS]["authorized"]):
        raise ValueError("La muestra, los pares y la mezcla no concilian")

    def enabled(key, name, universe, minutes):
        row = parameters[name]
        per_case = row["calls"] * (row["input_tokens"] * prices["input"] +
                                   row["output_tokens"] * prices["output"]) / 1_000_000
        return Candidate(key, universe, groups[key]["conditional_monthly"],
                         row["earliest_authorized_month"], row["earliest_cash_month"],
                         minutes, row["contract_share"], row["annual_cap_hours"],
                         row["marginal_rate"], per_case, tuple(row.get("parallel", [])),
                         source=row["source_id"])

    manual = operations["field_estimate"]["minutes_per_order"]
    documents = enabled(DOCS, "documents", groups[DOCS]["universe"], timing["minutes"])
    field = enabled(FIELD, "field", discovery["eligible_orders"] // 12,
                    manual * parameters["field"]["effectiveness"])
    inactive = [Candidate(row["case_id"], row["universe"], 0, source=row["case_id"])
                for row in scopes if row["case_id"] not in (DOCS, FIELD)]
    scenarios = {name: Scenario(name, **values) for name, values in parameters["scenarios"].items()}
    costs = [{**item, "cost": item["engineering"] * parameters["rates"]["engineering"]
              + item["specialist"] * parameters["rates"]["specialist"] + item["preparation"]}
             for item in parameters["build"]]
    phases = {item["phase"]: item["cost"] for item in costs}
    baseline = {
        "field_total": discovery["eligible_orders"] * manual / 60 * parameters["field"]["loaded_rate"],
        "field_addressable": discovery["conditionally_covered_orders"] * manual / 60 * parameters["field"]["loaded_rate"],
        "document_annual_addressable_count": documents.population * 12,
        "document_addressable": timing["manual_hours_month"] * 12 * parameters["documents"]["loaded_rate"],
        "document_total": None,
        "portal_allocated_cost": operations["portal_contract"]["portal_allocated_usd"],
        "portal_cost_per_query": None,
        "portal_cash": operations["portal_contract"]["portal_cash_usd"],
        "new_revenue": 0, "monetized_risk": 0,
    }
    expected = sum(documents.shadow) * documents.inference
    if expected > parameters["poc_reserve"]:
        raise ValueError("La inferencia prevista excede la reserva")
    poc = {"construction": phases["POC"], "inference_reserve": parameters["poc_reserve"],
           "inference_expected": expected, "spending_cap": phases["POC"] + parameters["poc_reserve"], "cash": 0}
    return {"parameters": parameters, "prices": prices, "scopes": scopes, "timing": timing,
            "cases": (documents, field, *inactive), "scenarios": scenarios, "build": costs,
            "baseline": baseline, "poc": poc, "portal": discovery["portal"],
            "estimator_example": {"monthly_hours": 200, "rate": 40, "monthly_value": 200 * 40,
                                  "annual_value": 200 * 40 * 12}}


def project(model, scenario, cases=None):
    if cases is None:
        cases = model["cases"]
    parameters = model["parameters"]
    fixed = parameters["fixed"]
    build_cost = sum(item["cost"] for item in model["build"])
    monthly_fixed = sum(amount for name, amount in fixed.items() if name != "start") / 12
    flows = [{"scenario": scenario.name, "month": 0, "cash_benefit": 0,
              "build": build_cost * scenario.build, "fixed_run": 0, "inference": 0,
              "total_cost": build_cost * scenario.build, "net_flow": -build_cost * scenario.build,
              "accumulated": -build_cost * scenario.build}]
    case_rows = []
    for row in cases:
        if max(row.population, *row.shadow, 0) > row.universe:
            raise ValueError(f"La cobertura supera al universo de {row.key}")
    for month in range(1, parameters["horizon_months"] + 1):
        year, month_in_year = divmod(month - 1, 12)
        if month_in_year == 0:
            used = {row.key: 0.0 for row in cases}
        cash = inference = 0.0
        for row in cases:
            shadow = row.shadow[month - 1] if month <= len(row.shadow) else 0
            permitted = row.permission_month is not None and month >= row.permission_month
            live = row.population if permitted else 0
            if shadow and live:
                raise ValueError("Sombra y operación se solapan en la misma población")
            ramp_year = (month - row.ramp_origin) // 12 if live and row.ramp_origin else year
            adoption = scenario.adoption[ramp_year] if live else 0
            adopted = live * adoption
            hours = adopted * row.minutes * scenario.effectiveness / 60
            remaining = max(0.0, row.cap - used[row.key])
            cash_eligible = permitted and row.cash_month is not None and month >= row.cash_month
            avoidable = min(hours * row.share, remaining) if cash_eligible else 0
            used[row.key] += avoidable
            benefit = avoidable * row.rate
            variable = (shadow + adopted) * row.inference
            cash += benefit
            inference += variable
            case_rows.append({
                "scenario": scenario.name, "case_id": row.key, "month": month,
                "permission_state": "conditional" if permitted else "authorized sample" if shadow else "pending",
                "execution": "operation" if live else "parallel" if shadow else "inactive",
                "authorized_population": shadow + live, "active_population": shadow + live,
                "parallel_processed": shadow, "adopted_fraction": adoption, "adopted_cases": adopted,
                "net_minutes_per_case": row.minutes, "net_hours": hours, "contract_share": row.share,
                "annual_cap_hours": row.cap, "cap_remaining_hours": max(0.0, remaining - avoidable),
                "avoidable_hours": avoidable, "capacity_hours": hours - avoidable, "marginal_rate": row.rate,
                "earliest_cash_month": row.cash_month, "inference_cost": variable,
                "cash_benefit": benefit, "source_id": row.source,
                "ramp": "ramp by first year of field use" if row.ramp_origin else "ramp by program year",
            })
        fixed_run = monthly_fixed * scenario.fixed if month >= fixed["start"] else 0
        cost = fixed_run + inference
        flows.append({"scenario": scenario.name, "month": month, "cash_benefit": cash,
                      "build": 0, "fixed_run": fixed_run, "inference": inference, "total_cost": cost,
                      "net_flow": cash - cost, "accumulated": flows[-1]["accumulated"] + cash - cost})
    return flows, case_rows


def npv(values, rate):
    return sum(value / (1 + rate) ** index for index, value in enumerate(values))


def payback(values):
    previous = values[0]
    for month, value in enumerate(values[1:], 1):
        current = previous + value
        if previous < 0 <= current:
            return month - 1 - previous / value
        previous = current
    return None


def annual_irr(values):
    signs = [value > 0 for value in values if value]
    if not signs or signs[0] or sum(a != b for a, b in zip(signs, signs[1:])) != 1:
        return None
    left, right = -.5, 1.0
    while npv(values, left) < 0:
        next_left = (left - 1) / 2
        if next_left == left:
            return None
        left = next_left
    while npv(values, right) > 0:
        right = 2 * right + 1
    for _ in range(100):
        candidate = (left + right) / 2
        if npv(values, candidate) > 0:
            left = candidate
        else:
            right = candidate
    return (1 + (left + right) / 2) ** 12 - 1


def metrics(model, flows):
    values = [row["net_flow"] for row in flows]
    discount = (1 + model["parameters"]["annual_discount"]) ** (1 / 12) - 1
    net_present_value = npv(values, discount)
    recovery = payback(values)
    cost = sum(row["total_cost"] for row in flows)
    benefit = sum(row["cash_benefit"] for row in flows)
    return {"npv_usd": net_present_value, "payback_months": recovery,
            "net_roi": (benefit - cost) / cost, "annual_irr": annual_irr(values),
            "benefit": benefit, "cost": cost, "end_cash": flows[-1]["accumulated"],
            "passes": net_present_value >= 0 and recovery is not None
                      and recovery <= model["parameters"]["payback_limit"]}


def field_at(model, month, *, own_ramp=False):
    return tuple(replace(row, permission_month=month, cash_month=month,
                         ramp_origin=month if own_ramp else None)
                 if row.key == FIELD else row for row in model["cases"])


def sensitivity(model):
    plan = model["scenarios"]["Plan"]
    settings = model["parameters"]["sensitivity"]
    bump = 1 + settings["relative"]
    baseline, case_rows = project(model, plan)
    center = metrics(model, baseline)
    variations = (
        ("Construction", replace(plan, build=plan.build * bump)),
        ("Fixed operations", replace(plan, fixed=plan.fixed * bump)),
        ("Adoption", replace(plan, adoption=[min(1, rate * bump) for rate in plan.adoption])),
        ("Effectiveness", replace(plan, effectiveness=plan.effectiveness * bump)),
    )
    impacts = [{"lever": name, "relative_change": settings["relative"],
                "npv_delta_usd": metrics(model, project(model, scenario)[0])["npv_usd"] - center["npv_usd"]}
               for name, scenario in variations]
    grid = []
    for cost in settings["build_grid"]:
        for effect in settings["effectiveness_grid"]:
            result = metrics(model, project(model, replace(plan, build=cost, effectiveness=effect))[0])
            grid.append({"construction": cost, "effectiveness": effect, "npv_usd": result["npv_usd"]})
    grid_center = next(row["npv_usd"] for row in grid if row["construction"] == row["effectiveness"] == 1)
    if not isclose(grid_center, center["npv_usd"], abs_tol=.01):
        raise ValueError("El centro de la grilla no concilia")

    widened = tuple(replace(row, universe=row.universe + 173) for row in model["cases"])
    same = baseline == project(model, plan, widened)[0]
    delayed, delayed_rows = project(model, plan, field_at(model, settings["field_delay_month"]))
    none_rows = project(model, plan, field_at(model, None))[1]
    cleared = all(row["cash_benefit"] == row["inference_cost"] == 0
                  for row in none_rows if row["case_id"] == FIELD)
    parallel_ok = all(row["cash_benefit"] == 0 and row["inference_cost"] > 0
                      for row in case_rows if row["parallel_processed"])
    delay_clears_cash = all(row["cash_benefit"] == row["inference_cost"] == 0
                            for row in delayed_rows if row["case_id"] == FIELD and 6 <= row["month"] < 9)
    if not all([same, cleared, parallel_ok, delay_clears_cash]):
        raise ValueError("Falló una regresión de alcance")
    regressions = {
        "no_change_when_only_universe_grows": same, "field_without_permission_is_zero": cleared,
        "parallel_inference_with_zero_cash": parallel_ok, "delay_blocks_cash": delay_clears_cash,
        "month_6_flow_before": baseline[6]["net_flow"], "month_6_flow_after": delayed[6]["net_flow"],
        "payback_before": center["payback_months"], "payback_after": metrics(model, delayed)["payback_months"],
    }
    results = {name: metrics(model, project(model, scenario)[0]) for name, scenario in model["scenarios"].items()}
    variant_month = settings["variant_field_month"]
    variants = {label: metrics(model, project(model, plan, field_at(model, variant_month, own_ramp=own))[0])
                for label, own in [("ramp_by_program_year", False), ("ramp_by_field_use_year", True)]}
    return {"impacts": impacts, "grid": grid, "scenarios": results,
            "regressions": regressions, "variants": variants}
