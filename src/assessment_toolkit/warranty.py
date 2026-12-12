"""Aplicación de reglas a ítems, con corte sobre la primera presentación."""
from datetime import datetime, timedelta, UTC

from .io import CASE, read_json


def build():
    plan = read_json(CASE / "warranty/period.json")
    batches, items, attempts = [], [], []
    extra = plan["items"] - 3 * plan["batches"]
    first = datetime.fromisoformat(plan["month"] + "-01").replace(tzinfo=UTC)
    affected_twice = plan["first_invalid"] - plan["affected_batches"]
    for i in range(plan["batches"]):
        batch_id = plan["showcase"] if i == 0 else f"WB-{8163 + i}"
        arrived = first + timedelta(minutes=130 + i * 57)
        stamp = arrived.isoformat()
        branch = f"BR-{1 + (i * 7) % 23:02}"
        batches.append({"batch_id": batch_id, "received_at": stamp, "branch": branch})
        item_count = 3 + int(0 < i <= extra)
        invalid_count = int(i < plan["affected_batches"]) + int(i < affected_twice)
        for j in range(item_count):
            item_id = f"{batch_id}-{j + 1:02}"
            items.append({"item_id": item_id, "batch_id": batch_id,
                          "serial": f"BQ-{61482 + i * 11 + j:06}",
                          "claimed_usd": 45 + (37 * i + 23 * j) % 720})
            reason = plan["reasons"][(i + j) % len(plan["reasons"])] if j < invalid_count else ""
            attempts.append({"attempt_id": f"{item_id}-A", "item_id": item_id,
                             "stamp": stamp, "reason": reason})
    retry = {"attempt_id": f"{plan['showcase']}-01-B", "item_id": f"{plan['showcase']}-01",
             "stamp": (datetime.fromisoformat(plan["close"]) + timedelta(minutes=35)).isoformat(), "reason": ""}
    return batches, items, attempts, retry


def measure(batches, items, attempts, cutoff):
    item_batch = {row["item_id"]: row["batch_id"] for row in items}
    first = {}
    for attempt in sorted(attempts, key=lambda row: (row["stamp"], row["attempt_id"])):
        if attempt["stamp"] < cutoff:
            first.setdefault(attempt["item_id"], attempt)
    if set(first) != set(item_batch):
        raise ValueError("El corte no incluye todas las primeras presentaciones")
    invalid = [key for key, row in first.items() if row["reason"]]
    return {
        "invalid_items": len(invalid), "unique_items": len(items),
        "affected_batches": len({item_batch[key] for key in invalid}), "received_batches": len(batches),
        "invalid_item_rate": len(invalid) / len(items),
        "affected_batch_rate": len({item_batch[key] for key in invalid}) / len(batches),
    }


def replay(attempts):
    seen = set()
    effects = set()
    trace = []
    for attempt in attempts:
        ident = attempt["attempt_id"]
        item = attempt["item_id"]
        if ident in seen:
            outcome = "duplicate_attempt_ignored"
        elif attempt["reason"]:
            outcome = "isolated_for_existing_approval"
        elif item in effects:
            outcome = "item_already_released"
        else:
            outcome = "released_to_existing_workflow"
            effects.add(item)
        seen.add(ident)
        trace.append({**attempt, "outcome": outcome})
    return trace
