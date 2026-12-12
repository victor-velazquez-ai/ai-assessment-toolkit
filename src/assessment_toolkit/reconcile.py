"""Concilia valores guardados por Office y evidencia de entrega."""
from __future__ import annotations

from math import isfinite, isclose
from pathlib import Path
import re

from openpyxl import load_workbook
from PIL import Image
from pptx import Presentation

from .capture import BOOKS
from .io import ART, CASE, ROOT, file_hash, read_json, write_json


def expected_cells(demo, folder):
    if demo == "D3":
        result = read_json(folder / "priorities.json")
        return {
            "Business priority": {
                f"{col}{i}": row[key] for i, row in enumerate(result["priorities"], 2)
                for col, key in [("E", "score"), ("F", "rank")]
            },
            "Technical route": {f"D{i}": row["route"] for i, row in enumerate(result["routes"], 2)},
            "Autonomy control": {f"C{i}": row["route"] for i, row in enumerate(result["routing_control"], 2)},
            "Warranty": {"E2": result["warranty"]["invalid_item_rate"],
                         "F2": result["warranty"]["affected_batch_rate"]},
        }
    if demo == "D4":
        result = read_json(folder / "readiness.json")
        expected = {}
        for i, row in enumerate(result["assets"], 2):
            levels = [value for value in row["levels"] if value is not None]
            expected[f"F{i}"] = sum(levels) / len(levels)
            expected.update({f"{col}{i}": row["actions"][step] for col, step in [
                ("G", "shadow"), ("H", "supervised_write"), ("I", "operate")
            ]})
        return {"Observed readiness": expected}
    expected = read_json(folder / "office-expected.json")["cells"]
    if demo == "D7":
        data = read_json(folder / "sensitivity.json")
        expected["One lever"] = {f"C{i}": row["npv_delta_usd"] for i, row in enumerate(data["impacts"], 2)}
        expected["NPV grid"] = {f"{'BCD'[i % 3]}{2 + i // 3}": row["npv_usd"]
                                for i, row in enumerate(data["grid"])}
    return expected


def tolerance(sheet, cell):
    column = re.match(r"[A-Z]+", cell).group()
    if sheet == "Metrics":
        return .01 if column in {"B", "F", "G", "H"} else 1e-6
    if sheet.endswith(" flows") or sheet in {"One lever", "NPV grid", "Build"}:
        return .01
    if sheet.endswith(" cases") and column == "S":
        return .01
    if sheet == "Today and POC" and cell in {"B7", "B8", "B10", "B15", "B16", "B18", "B19"}:
        return .01
    return 1e-6


def compare(actual, expected, tol):
    if expected is None:
        return actual is None or actual == ""
    if isinstance(expected, bool):
        return actual is expected
    if isinstance(expected, (int, float)):
        return type(actual) in (int, float) and isfinite(actual) and isclose(actual, expected, abs_tol=tol, rel_tol=0)
    return actual == expected


def png(path, *, size=None):
    with Image.open(path) as img:
        if img.format != "PNG":
            raise ValueError(f"{path.name}: formato incorrecto")
        width, height = img.size
        if size and (width, height) != size:
            raise ValueError(f"{path.name}: {width}×{height}; esperado {size}")
        if min(width, height) < 200:
            raise ValueError(f"{path.name}: resolución insuficiente")
        img.verify()
    with Image.open(path) as img:
        if len(img.convert("RGBA").convert("RGB").resize((120, 80)).getcolors(9600)) < 15:
            raise ValueError(f"{path.name}: contenido insuficiente")
    return {"sha256": file_hash(path), "width": width, "height": height}


def check_office(demo, *, write=True):
    folder = ART / demo
    base = BOOKS[demo]
    original = folder / f"{base}.xlsx"
    saved = folder / f"{base}-recalculated.xlsx"
    originals = load_workbook(original)
    # La copia en modo lectura permite comprobar cada valor guardado sin fórmulas.
    recalc = load_workbook(saved, data_only=True)
    recalc_formulas = load_workbook(saved)
    prior = load_workbook(original, data_only=True)
    expected = expected_cells(demo, folder)
    errors, snapshot = [], {}
    count = 0
    for sheet, cells in expected.items():
        for address, value in cells.items():
            actual = recalc[sheet][address].value
            count += 1
            if not compare(actual, value, tolerance(sheet, address)):
                errors.append(f"{sheet}!{address}: {actual!r} ≠ {value!r}")
            if originals[sheet][address].data_type == "f" and recalc_formulas[sheet][address].data_type != "f":
                errors.append(f"{sheet}!{address}: se perdió una fórmula")
            if not sheet.endswith((" cases", " flows")) or address in {"G8", "H27", "H28"}:
                snapshot.setdefault(sheet, {})[address] = {
                    "before": prior[sheet][address].value, "after": actual, "python": value,
                }
    chart = read_json(ROOT / "cases/charts.json").get(demo)
    assets = {}
    if chart:
        sheet = recalc_formulas[chart["sheet"]]
        if len(sheet._charts) != 1 or len(sheet._charts[0].series) != len(chart["series"]):
            errors.append(f'{chart["sheet"]}: cantidad de gráficas o series incorrecta')
        else:
            title = "".join(run.t for p in sheet._charts[0].title.tx.rich.p for run in p.r)
            series = [sheet.cell(1, index).value for index in range(2, len(chart["series"]) + 2)]
            if title != chart["title"] or series != chart["series"]:
                errors.append(f'{chart["sheet"]}: títulos o series diferentes del manifiesto')
        assets[chart["file"]] = png(folder / chart["file"])
    for book in (originals, recalc, recalc_formulas, prior):
        book.close()
    if errors:
        raise ValueError(f"{demo}: {len(errors)} diferencias\n" + "\n".join(errors[:25]))
    result = {"passed": True, "cells_checked": count, "original": file_hash(original),
              "recalculated": file_hash(saved), "key_values_before_and_after": snapshot, "visuals": assets,
              "tolerances": {"money_usd": .01, "fraction_and_months": 1e-6}}
    if write:
        write_json(folder / "office-check.json", result)
        print(f"{demo} · {count:,} celdas conciliadas")
    return result


def pdf(path, expected_pages):
    raw = path.read_bytes()
    if not raw.startswith(b"%PDF-") or b"%%EOF" not in raw[-1024:]:
        raise ValueError(f"{path.name}: PDF incompleto")
    pages = len(re.findall(rb"/Type\s*/Page\b", raw))
    if pages and pages != expected_pages:
        raise ValueError(f"{path.name}: {pages} páginas en el PDF; se esperaban {expected_pages}")
    return {"sha256": file_hash(path), "pages": expected_pages, "count_from_pdf_objects": pages or None}


def check_claims(doc, folder, baseline_npv):
    deck = Presentation(folder / "decision.pptx")
    notes = (folder / "speaker-notes.md").read_text(encoding="utf-8")
    report = (folder / "informe.typ").read_text(encoding="utf-8")
    if len(deck.slides) != len(doc["slides"]):
        raise ValueError("Cantidad de láminas distinta a la fuente")
    for slide, source in zip(deck.slides, doc["slides"]):
        all_text = [shape.text for shape in slide.shapes if shape.has_text_frame]
        if source["title"] not in all_text or source["body"] not in all_text:
            raise ValueError("Texto de lámina desactualizado")
        if source["notes"] != slide.notes_slide.notes_text_frame.text:
            raise ValueError("Notas PPTX desactualizadas")
    if any(card["notes"] not in notes for card in doc["slides"]):
        raise ValueError("Guía del ponente desactualizada")
    claims = {item["id"]: item for item in doc["claims"]}
    for key, item in claims.items():
        if item["as_of"] != doc["date"] or item["screen"] not in report:
            raise ValueError(f"Afirmación {key} fuera de fecha o ausente del informe")
    second = deck.slides[1]
    for key in ("POC_CAP", "LOW_NPV", "LOW_PAYBACK", "PLAN_NPV"):
        if claims[key]["screen"] not in second.notes_slide.notes_text_frame.text:
            raise ValueError(f"La lámina 2 perdió la fuente {key}")
    if "month25" in doc["version"] and (
        baseline_npv in report or baseline_npv in notes or claims["PLAN_NPV"]["criterion_passed"]
    ):
        raise ValueError("La variante arrastra una afirmación positiva del plan base")
    books = {
        "inversion.xlsx": ART / "D6/inversion-recalculated.xlsx",
        "sensibilidad.xlsx": ART / "D7/sensibilidad-recalculated.xlsx",
    }
    opened = {name: load_workbook(path, data_only=True) for name, path in books.items()}
    try:
        for item in claims.values():
            document, reference = item["source"].split(" / ")
            if document in opened:
                sheet, address = reference.split("!")
                actual = opened[document][sheet][address].value
                if not compare(actual, item["value"], tolerance(sheet, address)):
                    raise ValueError(f'{item["id"]} no concilia con {item["source"]}')
            elif document == "D2/discovery.json":
                if read_json(ART / document)[reference] != item["value"]:
                    raise ValueError(f'{item["id"]} no concilia con el resultado SQL')
    finally:
        for book in opened.values():
            book.close()
    return len(claims)


def check_delivery(*, write=True):
    path = ART / "D8"
    report = read_json(path / "decision.json")
    field_variant = read_json(path / "month25/decision.json")
    for name in BOOKS:
        evidence = read_json(ART / name / "office-check.json")
        folder = ART / name
        stem = BOOKS[name]
        originals_ok = evidence["original"] == file_hash(folder / f"{stem}.xlsx")
        recalculated_ok = evidence["recalculated"] == file_hash(folder / f"{stem}-recalculated.xlsx")
        visuals_ok = all(item["sha256"] == file_hash(folder / filename)
                         for filename, item in evidence["visuals"].items())
        if not (evidence["passed"] and originals_ok and recalculated_ok and visuals_ok):
            raise ValueError(f"{name} sin recálculo conciliado vigente")
    if not report["reviewed_catalog"] or not (path / "handoff.json").is_file():
        raise ValueError("D8 requiere revisión del catálogo y traspaso")
    base_npv = next(row["screen"] for row in report["claims"] if row["id"] == "PLAN_NPV")
    checked, assets = 0, {}
    for folder, doc in [(path, report), (path / "month25", field_variant)]:
        checked += check_claims(doc, folder, base_npv)
        pages = sorted(folder.glob("pagina-*.png"))
        if not 4 <= len(pages) <= 6:
            raise ValueError(f"{folder.name}: {len(pages)} páginas renderizadas; se esperaban de cuatro a seis")
        slides = list((folder / "laminas").glob("*.[pP][nN][gG]"))
        if len(slides) != len(doc["slides"]):
            raise ValueError(f"{folder.name}: falta la exportación de alguna lámina")
        for asset in pages:
            assets[asset.relative_to(path).as_posix()] = png(asset, size=(1224, 1584))
        for asset in slides:
            assets[asset.relative_to(path).as_posix()] = png(asset, size=(1920, 1080))
        for filename, length in [("informe.pdf", len(pages)), ("decision.pdf", len(slides))]:
            asset = folder / filename
            assets[asset.relative_to(path).as_posix()] = pdf(asset, length)
        for filename in ("informe.typ", "speaker-notes.md", "decision.pptx", "decision.json", "claims.json"):
            asset = folder / filename
            assets[asset.relative_to(path).as_posix()] = {"sha256": file_hash(asset)}

    # La nota retenida se ejecuta como control aislado. Nunca alimenta la entrega.
    obsolete = {"id": "PLAN_NPV", "date": report["date"], "screen": base_npv,
                "criterion_passed": True, "source": report["claims"][1]["source"]}
    fresh = field_variant["claims"][1]
    stale_fields = [field for field in ("screen", "criterion_passed", "source") if obsolete[field] != fresh[field]]
    if stale_fields != ["screen", "criterion_passed", "source"]:
        raise ValueError("El control de nota obsoleta no ejercitó el cambio")
    handoff = read_json(path / "handoff.json")
    if (not handoff["regression"]["alarm_fired"] or handoff["next_order"]["retrievals"] != 0
        or handoff["next_order"]["destination"] != "supervisor"):
        raise ValueError("La orden después de la reversión no llegó al supervisor")
    result = {"passed": True, "claims_checked": checked, "presentations": 2, "assets": assets,
              "stale_note_control": {"label": "control didáctico", "detected": stale_fields},
              "voice_state": "voice-ready", "version": report["version"], "month25_version": field_variant["version"]}
    if write:
        write_json(path / "delivery-check.json", result)
        state = read_json(path / "delivery-state.json")
        state["state"] = "voice-ready"
        state["reconciliation_sha256"] = file_hash(path / "delivery-check.json")
        write_json(path / "delivery-state.json", state)
        print(f"D8 · {checked} afirmaciones conciliadas · apto para voz")
    return result
