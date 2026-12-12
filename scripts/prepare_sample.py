"""Genera la muestra original para el responsable del caso, antes de congelarla."""
from datetime import date, timedelta
import random

from assessment_toolkit.io import CASE, file_hash, read_json, write_csv, write_json, write_text
from assessment_toolkit.poc import normalize


def main():
    if (CASE / "FROZEN.md").is_file():
        raise SystemExit("La muestra ya está congelada.")
    design = read_json(CASE / "finance/paired-design.json")
    rng = random.Random(261130)
    schedule = [name for name, group in design["groups"].items() for _ in range(group["count"])]
    rng.shuffle(schedule)
    used = {name: 0 for name in design["groups"]}
    mix = [("Hinge assembly", "Latch returned evenly after the second cycle."),
           ("Ignition module", "Pilot stayed on through restart; branch retained old insulator."),
           ("Drain thermostat", "Joint dried after replacement and cool-down."),
           ("Pan latch", "Lever cleared guard at operating temperature."),
           ("Fan switch", "Switch opened on release; wiring was dry."),
           ("Oven seal", "Upper corner seated after final adjustment.")]
    sample, refs, times = [], [], []
    for i, form in enumerate(schedule):
        group = design["groups"][form]
        index = used[form]
        used[form] += 1
        pair = (index // 2) % 9
        offset = (pair + 1) * (1 if index % 2 == 0 else -1) if index < group["count"] - 1 else 0
        manual = group["manual"] * (1 + offset * .012)
        assisted = group["assisted"] * (1 + offset * .012)
        correction = group["correction"] + offset * .025
        ident = f"{design['document_prefix']}-{i + 1:03}"
        part, note = mix[(i + rng.randrange(len(mix))) % len(mix)]
        branch = 1 + (i * 7) % 23
        serial = f"BRQ-{421683 + i * 13}"
        inspection = date(2026, 11, 2) + timedelta(days=i % 24)
        expiry = inspection + timedelta(days=365 + (i % 3) * 30)
        measured = "Fahrenheit" if i % 13 else "Celsius"
        reading = rng.randrange(160, 281) if measured == "Fahrenheit" else rng.randrange(70, 130)
        fields = {"serial": serial, "type": part, "unit": measured, "expiry": expiry.isoformat()}
        # Las piezas de marcado conservan la corrección y el rastro visible de lectura.
        if form == "Marked":
            prev = (expiry - timedelta(days=1)).isoformat()
            body = (f"BR-{branch:02} / EAST INTAKE · REPLACEMENT SLIP {ident}\n"
                    f"{part}  |  {serial}\n"
                    f"Observed {reading} {measured} during final hold on {inspection}.\n"
                    f"Previous box crossed out: {prev}. Correct expiry in margin: {expiry}.\n"
                    f"{note}\nCloseout: WO-{880193 + i * 9}. Copy retained by branch.\n")
        else:
            body = (f"HEAT-CYCLE CERTIFICATE {ident}                         Page 1 of 1\n"
                    f"Order WO-{880193 + i * 9} / Branch {branch:02} / Inspected {inspection}\n"
                    f"Serial         {serial}\nEquipment      {part}\n"
                    f"Final reading  {reading} {measured}\nValid through  {expiry}\n"
                    f"Service remarks: {note}\n")
        file = f"documents/{ident}.txt"
        path = CASE / "poc" / file
        write_text(path, body)
        sample.append({"id": ident, "file": file, "sha256": file_hash(path), "format": form})
        second = fields.copy()
        if form == "Marked" and i % 6 == 0:
            second["expiry"] = prev
        refs.append({
            "id": ident, "version": "reference-v1", "adjudicator": "Elisa Ternlow",
            "independent_reads": [{"reviewer": "Intake reviewer A", "fields": fields},
                                  {"reviewer": "Intake reviewer B", "fields": second}],
            "fields": {key: normalize(key, value) for key, value in fields.items()},
            "page": {key: 1 for key in fields},
            "reason": "Use the signed margin correction." if second != fields else "Both readings agree with the page.",
        })
        intake, read, compare = .5, (assisted - correction) / 2, .75
        times.append({
            "id": ident, "format": form, "source_id": design["source_id"],
            "manual_active": round(manual, 8), "assisted_active": round(assisted, 8),
            "correction": round(correction, 8), "wait_separate": .2 + (i % 7) * .05,
            "intake": intake, "read": round(read, 8), "compare": compare,
            "close": round(assisted - correction - intake - read - compare, 8),
            "mode_first": "manual" if i % 2 == 0 else "assisted",
        })
    write_json(CASE / "poc/sample.json", sample)
    write_json(CASE / "poc/reference.json", refs)
    write_csv(CASE / "finance/paired-times.csv", times)


if __name__ == "__main__":
    main()
