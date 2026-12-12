from collections import Counter
from copy import deepcopy
from datetime import datetime, timedelta
import sqlite3

import pytest

from assessment_toolkit.demos import d1, d2, d4, d5
from assessment_toolkit.io import ART, CASE, file_hash, read_json
from assessment_toolkit.poc import controls, evaluate, normalize, reference_rows
from assessment_toolkit import warranty


def test_rollup_is_a_reconciliation(tmp_path):
    path = d2.seed(tmp_path / "orders.sqlite")
    result = d2.discover(path)
    assert result["closed_orders"] == 31836
    assert result["conditionally_covered_orders"] == 9756
    assert result["live_permission_orders"] == 0
    assert [row["count"] for row in result["reconciliation"]] == [16764, 14882, 14098, 14004]
    assert [row["removed"] for row in result["reconciliation"]] == [0, 1882, 784, 94]
    assert result["qualifying_events"] - result["interventions"] == 1
    assert result["interventions"] - result["eligible_orders"] == 1
    second = d2.seed(tmp_path / "same.sqlite")
    assert file_hash(path) == file_hash(second)
    with sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True) as readonly:
        with pytest.raises(sqlite3.OperationalError, match="readonly"):
            readonly.execute("DELETE FROM work_orders")


def test_portal_attribution_changes_only_for_linked_in_window_ticket(tmp_path):
    path = d2.seed(tmp_path / "portal.sqlite")
    result = d2.discover(path)
    assert [(r["valid_requests"], r["resolved_without_ticket"]) for r in result["portal"]] == [
        (1717, 625), (1931, 914),
    ]
    with sqlite3.connect(path) as writable:
        request, queried = writable.execute("""
            SELECT r.status_request_id, r.queried_at
            FROM portal_receipts r JOIN portal_resolutions USING (status_request_id)
            LEFT JOIN desk_tickets USING (status_request_id)
            WHERE r.status_request_id GLOB 'PS-1[0-9][0-9][0-9][0-9]' AND desk_tickets.ticket_id IS NULL
            ORDER BY r.queried_at LIMIT 1
        """).fetchone()
        stamp = datetime.fromisoformat(queried) + timedelta(hours=10)
        writable.execute("INSERT INTO desk_tickets VALUES(?,?,?)", ("SD-CONTROL", request, d2.timestamp(stamp)))
    measured = d2.discover(path)
    assert measured["portal"][0]["resolved_without_ticket"] == result["portal"][0]["resolved_without_ticket"] - 1
    assert measured["portal"][0]["valid_requests"] == result["portal"][0]["valid_requests"]
    assert measured["portal"][1] == result["portal"][1]


def test_replay_keeps_real_lead_correction(tmp_path):
    result = d1.run("review", tmp_path)
    assert result["cache_hit"] and result["reviews"] == 4
    assert result["model_id"] == "claude-haiku-5-5"
    catalog = read_json(tmp_path / "reviewed-catalog.json")
    assert Counter(row["review"]["disposition"] for row in catalog["rows"]) == {"accept": 3, "correct": 1}
    row = next(row for row in catalog["rows"] if row["candidate_id"] == "field_minutes")
    assert row["value"] == row["proposed_value"] == 16.75
    assert row["open_issue"] != row["proposed_open_issue"]
    transcript = d1.TRANSCRIPT.read_text(encoding="utf-8")
    assert transcript[row["start"]:row["end"]] == row["quote"]


def test_review_requires_a_disposition_for_every_candidate():
    request, transcript = d1.request()
    artifact = read_json(ART / "D1/saved-response.json")
    candidates = d1.locate(artifact["structured_output"], transcript)
    records = read_json(d1.REVIEW)["dispositions"]
    with pytest.raises(ValueError, match="disposición"):
        d1.apply_review(candidates, transcript, records[:-1])


def test_warranty_retry_keeps_original_denominator():
    specification = read_json(CASE / "warranty/period.json")
    batches, items, attempts, retry = warranty.build()
    measured = warranty.measure(batches, items, attempts, specification["close"])
    assert measured == warranty.measure(batches, items, attempts + [retry], specification["close"])
    assert [measured[key] for key in ("invalid_items", "unique_items", "affected_batches", "received_batches")] == [
        223, 2843, 177, 731
    ]
    trace = warranty.replay([attempts[0], retry, retry])
    assert [row["outcome"] for row in trace] == [
        "isolated_for_existing_approval", "released_to_existing_workflow", "duplicate_attempt_ignored"
    ]


def test_permission_is_action_specific(tmp_path):
    actual = d4.run(tmp_path, books=False)
    assert actual["assets"][0]["levels"] == [4, 4, 3, 4]
    assert not actual["assets"][0]["actions"]["shadow"]
    assert actual["assets"][1]["actions"]["shadow"]
    ctrl = actual["controls"]
    assert not ctrl["only_maturity_changes"]["shadow"]
    assert ctrl["specific_simulated_sample_grant"]["shadow"]
    assert not ctrl["write_without_reversal"]["supervised_write"]
    assert not ctrl["operation_without_on_call"]["operate"]


def test_architecture_checks_rights_before_retrieval():
    spec = read_json(CASE / "architecture.json")
    allowed, revoked = (d5.trace(spec, state) for state in ("allowed", "revoked"))
    assert allowed["order"] == revoked["order"] == "WO-FINCH"
    assert allowed["steps"].index("check entitlement before retrieval") < allowed["steps"].index("retrieve authorized revision")
    assert revoked["retrievals"] == 0 and not revoked["citations"]
    assert d5.trace(spec, "conflict")["destination"] == "supervisor"
    expired = deepcopy(spec)
    expired["rights"][0]["expires"] = "2026-01-01"
    assert d5.trace(expired, "allowed")["retrievals"] == 0


def test_poc_boundary_and_independent_failures():
    results, _trace = controls()
    assert [row["first_complete"] for row in results] == [105, 104, 105, 105]
    assert [row["critical_escapes"] for row in results] == [0, 0, 1, 0]
    assert [row["accepted"] for row in results] == [True, False, False, False]
    assert results[0]["median_reduction"] == pytest.approx(.54)
    assert results[3]["median_reduction"] == pytest.approx(.425)


def test_invalid_time_requires_repeating_the_pair():
    contract, refs = reference_rows()
    _, traces = controls()
    records = deepcopy(traces["boundary"])
    records[0]["manual_active"] = 0
    with pytest.raises(ValueError, match="repetir"):
        evaluate(contract, refs, records)
    assert normalize("serial", " brq-557 ") == "BRQ557"
    assert normalize("unit", "fahrenheit") == "F"
    assert normalize("expiry", "2026-02-31") is None
