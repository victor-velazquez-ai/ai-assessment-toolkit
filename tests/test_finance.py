from dataclasses import replace

import pytest

from assessment_toolkit.finance import FIELD, annual_irr, data, field_at, metrics, payback, project, sensitivity
from assessment_toolkit.io import ART, read_json


@pytest.fixture
def model():
    return data(read_json(ART / "D2/discovery.json"))


def test_reference_finance_and_lead_ramp(model):
    result = sensitivity(model)
    for name, van, crossing, roi, irr in [
        ("Plan", 59629.69, 25.21, .5117, .3472),
        ("Low", -26093.45, 35.64, .0110, .0076),
        ("Stress", -110813.13, None, -.3802, -.2943),
    ]:
        score = result["scenarios"][name]
        assert score["npv_usd"] == pytest.approx(van, abs=.01)
        assert score["payback_months"] == (pytest.approx(crossing, abs=.01) if crossing is not None else None)
        assert score["net_roi"] == pytest.approx(roi, abs=.0001)
        assert score["annual_irr"] == pytest.approx(irr, abs=.0001)
        assert score["passes"] is (name == "Plan")
    values = result["variants"]
    assert values["ramp_by_program_year"]["npv_usd"] == pytest.approx(-23739.03, abs=.01)
    assert values["ramp_by_field_use_year"]["npv_usd"] == pytest.approx(-50529.78, abs=.01)
    assert result["regressions"]["payback_after"] == pytest.approx(26.39, abs=.01)
    assert result["regressions"]["month_6_flow_after"] == pytest.approx(837.06, abs=.01)


def test_payment_is_capped_and_shadows_have_no_benefit(model):
    plan = model["scenarios"]["Plan"]
    flows, cases = project(model, plan)
    assert len(flows) == 37 and len(cases) == 9 * 36
    assert flows[0]["net_flow"] == -140992
    shadow = [row for row in cases if row["parallel_processed"]]
    assert [row["parallel_processed"] for row in shadow] == [58, 62]
    assert all(row["cash_benefit"] == row["adopted_cases"] == 0 for row in shadow)
    assert sum(row["inference_cost"] for row in shadow) == pytest.approx(3.9948)
    for name, cap in [("field_diagnosis", 1277), ("document_capture", 1133)]:
        for year in range(3):
            hours = sum(row["avoidable_hours"] for row in cases
                        if row["case_id"] == name and (row["month"] - 1) // 12 == year)
            assert hours <= cap + 1e-6
    assert model["poc"]["spending_cap"] == pytest.approx(26291.65)
    assert model["timing"]["saved_total"] == pytest.approx(939.25)
    assert model["timing"]["minutes"] == pytest.approx(7.865120, abs=1e-6)


def test_first_year_of_field_use_is_relative_to_permission(model):
    plan = model["scenarios"]["Plan"]
    _, rows = project(model, plan, field_at(model, 25, own_ramp=True))
    field = [row for row in rows if row["case_id"] == FIELD]
    assert all(row["inference_cost"] == row["cash_benefit"] == 0 for row in field[:24])
    assert {row["adopted_fraction"] for row in field[24:]} == {.54}


def test_investment_metrics_handle_absence_and_multiple_changes():
    assert payback([-100, 25, 100]) == 1.75
    assert payback([-100, 10, 20]) is None
    assert annual_irr([-10, -3, 0]) is None
    assert annual_irr([-10, 30, -25, 9]) is None
