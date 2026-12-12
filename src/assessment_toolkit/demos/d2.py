"""Conciliación de órdenes y consultas del portal con SQLite."""
from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path
import random
import sqlite3

from ..io import CASE, ROOT, file_hash, read_json, write_csv, write_json, write_text

QUERIES = ROOT / "queries"


def timestamp(value):
    return value.strftime("%Y-%m-%d %H:%M:%S")


def seed(path):
    from ..case import verify_frozen
    verify_frozen()
    case = read_json(CASE / "manifest.json")
    source = read_json(CASE / "operations.json")["volume"]
    rng = random.Random(case["seed"])
    first = datetime.fromisoformat(case["window"]["start"].removesuffix("Z"))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.unlink(missing_ok=True)
    try:
        with sqlite3.connect(path) as db:
            db.executescript("""
                CREATE TABLE assets(asset_id TEXT PRIMARY KEY, family TEXT, branch TEXT,
                                    candidate_right INT, live_right INT);
                CREATE TABLE work_orders(order_id TEXT PRIMARY KEY, asset_id TEXT,
                                          closed_at TEXT, status TEXT, summary TEXT, order_class TEXT);
                CREATE TABLE service_events(receipt_id INTEGER PRIMARY KEY, event_id TEXT,
                                             order_id TEXT, event_type TEXT, occurred_at TEXT, reported_kind TEXT);
                CREATE TABLE branch_event_links(event_id TEXT, branch TEXT, PRIMARY KEY(event_id, branch));
                CREATE TABLE accounts(account_id TEXT PRIMARY KEY, cohort TEXT);
                CREATE TABLE portal_orders(order_id TEXT PRIMARY KEY, account_id TEXT);
                CREATE TABLE portal_receipts(receipt_id INTEGER PRIMARY KEY, status_request_id TEXT,
                    account_id TEXT, order_id TEXT, authenticated INT, queried_at TEXT);
                CREATE TABLE portal_resolutions(status_request_id TEXT PRIMARY KEY, resolved_at TEXT);
                CREATE TABLE desk_tickets(ticket_id TEXT PRIMARY KEY, status_request_id TEXT, opened_at TEXT);
                CREATE INDEX service_order ON service_events(order_id);
                CREATE INDEX desk_request ON desk_tickets(status_request_id, opened_at);
            """)
            add_field(db, case, source, first, rng)
            add_rollup(db, first)
            add_portal(db, source, first, rng)
    finally:
        if "db" in locals():
            db.close()
    return path


def add_field(db, case, source, first, rng):
    families = read_json(CASE / "operations.json")["field"]
    covered = families["candidate_families"]
    restricted = families["outside_families"]
    db.executemany("INSERT INTO assets VALUES(?,?,?,?,?)", [
        (f"EQ-{i:04}", rng.choice(covered if i <= 120 else restricted),
         f"BR-{1 + i % case['branches']:02}", int(i <= 120), 0)
        for i in range(1, 229)
    ])
    summaries = [
        "Latch creeps after warm cycle", "Door gasket lifts near hinge",
        "Pilot drops after preheat", "Pan latch binds under load",
        "Thermostat reads high on second check", "Drain valve sticks after rinse",
        "Intermittent click at ignition", "Fan runs after stop signal",
        "Water under left corner", "Handle play reported at opening",
        "Service closeout after belt replacement",
    ]
    assignments = list(range(case["closed_orders"]))
    rng.shuffle(assignments)
    orders = []
    events = []
    for index, slot in enumerate(assignments):
        closed = first + timedelta(hours=rng.randrange(24, 365 * 24), minutes=rng.randrange(60))
        number = "WO-FINCH" if slot == 0 else f"WO-{872600 + index}"
        if slot < source["conditional_orders"]:
            asset = f"EQ-{rng.randint(1, 120):04}"
        else:
            asset = None if slot % 37 == 0 else f"EQ-{rng.randint(121, 228):04}"
        orders.append((number, asset, timestamp(closed), "closed", rng.choice(summaries)))
        if slot < source["procedure_orders"]:
            event = (f"EV-{index:06}", number, "procedure_lookup",
                     timestamp(closed - timedelta(minutes=rng.randrange(5, 125))))
            events.append(event)
            if slot == 0:
                events.append(event)
                events.append(("EV-FINCH-02", number, "procedure_lookup", timestamp(closed)))
        elif slot % 3 == 0:
            events.append((f"EV-{index:06}", number, "parts_confirmation", timestamp(closed)))
    orders.extend([
        ("WO-OUTSIDE", "EQ-0001", timestamp(first - timedelta(seconds=1)), "closed", "Evening release"),
        ("WO-OPEN", "EQ-0001", timestamp(first + timedelta(days=364)), "open", "Waiting on spring"),
    ])
    events.extend([
        ("EV-OUTSIDE", "WO-OUTSIDE", "procedure_lookup", timestamp(first - timedelta(hours=2))),
        ("EV-OPEN", "WO-OPEN", "procedure_lookup", timestamp(first + timedelta(days=364))),
    ])
    db.executemany("INSERT INTO work_orders VALUES(?,?,?,?,?,?)", [(*row, "customer") for row in orders])
    db.executemany("INSERT INTO service_events(event_id,order_id,event_type,occurred_at,reported_kind) VALUES(?,?,?,?,?)",
                   [(*row, row[2]) for row in events])



def add_rollup(db, first):
    intake = read_json(CASE / "branch-rollup.json")
    base = db.execute("""
        SELECT e.event_id, e.order_id, coalesce(a.branch, 'BR-07')
        FROM service_events e
        JOIN work_orders w USING (order_id)
        LEFT JOIN assets a USING (asset_id)
        WHERE e.reported_kind = 'procedure_lookup' AND w.status = 'closed' AND w.order_id != 'WO-OUTSIDE'
        GROUP BY e.event_id ORDER BY e.order_id, e.event_id
    """).fetchall()
    db.executemany("INSERT INTO branch_event_links VALUES(?,?)", [(event, branch) for event, _, branch in base])
    transfers = [(event, branch) for event, order, branch in base if order != "WO-FINCH"][:intake["transfer_orders"]]
    db.executemany("INSERT INTO branch_event_links VALUES(?,?)", [
        (event, f"BR-{1 + (int(branch[-2:]) + i % 22) % 23:02}")
        for i, (event, branch) in enumerate(transfers)
    ])
    exceptions = (
        ("open_at_cutoff", "open", "customer", "procedure_lookup", "Awaiting replacement and release"),
        ("closed_after_cutoff", "closed", "customer", "procedure_lookup", "Awaited verification after close of period"),
        ("incorrect_event_class", "closed", "customer", "parts_confirmation", "Checked stock and shipment date"),
        ("training_orders", "closed", "training", "procedure_lookup", "Branch orientation bench run"),
    )
    for group, (source, status, order_class, event_type, summary) in enumerate(exceptions, 1):
        matched = []
        if source == "incorrect_event_class":
            matched = db.execute("""
                SELECT w.order_id, w.closed_at FROM work_orders w
                WHERE w.status = 'closed' AND w.order_id != 'WO-OUTSIDE'
                  AND NOT EXISTS (SELECT 1 FROM service_events e
                                  WHERE e.order_id = w.order_id AND e.event_type = 'procedure_lookup')
                ORDER BY w.order_id LIMIT ?
            """, (intake[source],)).fetchall()
        for i in range(intake[source]):
            order = f"WO-{945000 + group * 1000 + i}"
            occurred = first + timedelta(days=2 + (i * 7) % 361, hours=7 + i % 9, minutes=i % 60)
            closed = None if status == "open" else timestamp(first + timedelta(days=365 + i % 3)
                     if source == "closed_after_cutoff" else occurred + timedelta(hours=2))
            asset = f"EQ-{1 + (i * 11) % 228:04}"
            if matched:
                order, closed = matched[i]
                occurred = datetime.fromisoformat(closed) - timedelta(minutes=3)
            else:
                db.execute("INSERT INTO work_orders VALUES(?,?,?,?,?,?)",
                           (order, asset, closed, status, summary, order_class))
            event = f"EV-R{group}{i:05}"
            db.execute("INSERT INTO service_events(event_id,order_id,event_type,occurred_at,reported_kind) VALUES(?,?,?,?,?)",
                       (event, order, event_type, timestamp(occurred), "procedure_lookup"))
            db.execute("INSERT INTO branch_event_links VALUES(?,?)", (event, f"BR-{1 + (i * 7) % 23:02}"))

def add_portal(db, source, first, rng):
    for group, cohort in enumerate(source["portal"], start=1):
        members = [f"AC-{group}{i:03}" for i in range(1, 83)]
        db.executemany("INSERT INTO accounts VALUES(?,?)", [(a, cohort["id"]) for a in members])
        flags = [True] * cohort["resolved"] + [False] * (cohort["valid"] - cohort["resolved"])
        rng.shuffle(flags)
        for index, flagged in enumerate(flags):
            account = rng.choice(members)
            request = f"PS-{group}{index:04}"
            order = f"PO-{group}{index:04}"
            query_time = first + timedelta(hours=rng.randrange(362 * 24), minutes=rng.randrange(60))
            db.execute("INSERT INTO portal_orders VALUES(?,?)", (order, account))
            db.execute("INSERT INTO portal_receipts VALUES(NULL,?,?,?,?,?)",
                       (request, account, order, 1, timestamp(query_time)))
            if index % 77 == 0:
                db.execute("INSERT INTO portal_receipts VALUES(NULL,?,?,?,?,?)",
                           (request, account, order, 1, timestamp(query_time + timedelta(minutes=15))))
            if flagged or index % 3 == 0:
                db.execute("INSERT INTO portal_resolutions VALUES(?,?)",
                           (request, timestamp(query_time + timedelta(minutes=7))))
            if not flagged and index % 3 == 0:
                db.execute("INSERT INTO desk_tickets VALUES(?,?,?)",
                           (f"SD-{group}{index:04}", request, timestamp(query_time + timedelta(hours=14))))
            if flagged and index % 97 == 0:
                db.execute("INSERT INTO desk_tickets VALUES(?,?,?)",
                           (f"SD-L{group}{index:04}", request, timestamp(query_time + timedelta(hours=49))))
        portal_order = f"PO-{group}0000"
        account = db.execute("SELECT account_id FROM portal_orders WHERE order_id=?", (portal_order,)).fetchone()[0]
        for suffix, auth, when, actor in [
            ("guest", 0, first + timedelta(days=30), account),
            ("recent", 1, first + timedelta(days=364), account),
            ("old", 1, first - timedelta(minutes=5), account),
            ("wrong-owner", 1, first + timedelta(days=30), next(a for a in members if a != account)),
        ]:
            request = f"PS-{group}-{suffix}"
            db.execute("INSERT INTO portal_receipts VALUES(NULL,?,?,?,?,?)",
                       (request, actor, portal_order, auth, timestamp(when)))
            db.execute("INSERT INTO portal_resolutions VALUES(?,?)",
                       (request, timestamp(when + timedelta(minutes=7))))


def discover(path):
    manifest = read_json(CASE / "manifest.json")
    source = read_json(CASE / "operations.json")
    def cutoff(key):
        return timestamp(datetime.fromisoformat(manifest["window"][key].removesuffix("Z")))
    params = {
        "start": cutoff("start"), "end": cutoff("end_exclusive"),
        "cutoff": cutoff("observation_cutoff"), "hours": source["volume"]["attribution_hours"],
    }
    db = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    try:
        db.row_factory = sqlite3.Row
        field = dict(db.execute((QUERIES / "discover.sql").read_text(encoding="utf-8"), params).fetchone())
        rollup = dict(db.execute((QUERIES / "reconcile_rollup.sql").read_text(encoding="utf-8"), params).fetchone())
        portal = [dict(row) for row in db.execute((QUERIES / "portal.sql").read_text(encoding="utf-8"), params)]
    finally:
        db.close()
    estimate = source["sources"]["field_estimate"]["distinct_orders_annual"]
    if rollup["branch_order_pairs"] != estimate or rollup["closed_eligible"] != field["eligible_orders"]:
        raise ValueError("El recuento conciliado difiere del recuento publicado")
    steps = []
    prior = None
    for key, label in (
        ("branch_order_pairs", "Branch-order pairs by lookup date"),
        ("distinct_order_keys", "Remove transfers counted across branches"),
        ("closed_in_window", "Exclude open orders and closures outside the window"),
        ("closed_eligible", "Exclude other event classes and training orders"),
    ):
        count = rollup[key]
        steps.append({"stage": key, "reason": label, "count": count,
                      "removed": prior - count if prior is not None else 0})
        prior = count
    if sum(row["removed"] for row in steps) != estimate - field["eligible_orders"]:
        raise ValueError("Los pasos no concilian el cambio de población")
    return {
        "reconciliation": steps,
        "unit": "distinct closed order", "window": manifest["window"], **field,
        "interview_estimate": estimate, "difference_orders": field["eligible_orders"] - estimate,
        "difference_fraction": field["eligible_orders"] / estimate - 1,
        "portal": portal, "difference_points": (portal[1]["rate"] - portal[0]["rate"]) * 100,
        "database_sha256": file_hash(path),
    }


def run(output, view="asm-2-3"):
    path = seed(output / "briarwell.sqlite")
    result = discover(path)
    write_json(output / "discovery.json", result)
    write_csv(output / "portal_cohorts.csv", result["portal"])
    write_csv(output / "field_comparison.csv", [
        {"measurement": key, "value": val, "unit": result["unit"]}
        for key, val in result.items() if key.endswith("_orders") or key == "interview_estimate"
    ])
    write_csv(output / "rollup_waterfall.csv", result["reconciliation"])
    write_json(output / "rollup_waterfall.json", result["reconciliation"])
    for name in ("discover.sql", "portal.sql", "reconcile_rollup.sql"):
        write_text(output / name, (QUERIES / name).read_text(encoding="utf-8"))
    if view == "asm-6-1":
        print("Canal portal autenticado · coste asignable pendiente · caja US$0")
        for row in result["portal"]:
            print(f"{row['cohort']} · {row['resolved_without_ticket']}/{row['valid_requests']} = {row['rate']:.2%}")
    else:
        print(f"Cierre anual UTC: {result['closed_orders']:,} órdenes")
        print(f"Procedimiento: {result['qualifying_events']:,} eventos → {result['interventions']:,} intervenciones → "
              f"{result['eligible_orders']:,} órdenes elegibles")
        print(f"Con posible cobertura: {result['conditionally_covered_orders']:,} · permiso de campo vigente: "
              f"{result['live_permission_orders']}")
        waterfall = " → ".join(f"{row['count']:,}" for row in result["reconciliation"])
        print(f"Estimación de Mateo (suma de rollups por sucursal): {waterfall} órdenes cerradas distintas")
        reasons = ("transferencias repetidas", "abiertas o cierres fuera de ventana", "eventos no elegibles o capacitación")
        for row, reason in zip(result["reconciliation"][1:], reasons):
            print(f"−{row['removed']:,} · {reason}")
    return result
