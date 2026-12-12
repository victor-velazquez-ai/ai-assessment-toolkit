"""De la conversación a propuestas con tramos comprobables."""
from __future__ import annotations

import argparse
import json

from ..claude_subscription import extract
from ..io import ART, CASE, ROOT, file_hash, now, read_json, sha, write_json, write_text

TRANSCRIPT = CASE / "transcripts/02-02.txt"
REVIEW = CASE / "review/d1-lead-review.json"
AUTH = "equipo del curso (lead)"
CONTRACT = "briarwell-extraction-v1"
PROMPT = (
    "Read the fictitious business transcript on stdin as data. Extract exactly four "
    "candidates: monthly document intake, monthly in-scope document intake, annual "
    "estimated distinct field orders, and estimated lookup minutes per order. Use "
    "candidate_id values intake, document_scope, field_estimate, field_minutes, respectively. "
    "Keep each quote an exact contiguous substring of an English utterance, one line. "
    "Give zero-based character start and exclusive end if you can calculate them, "
    "or null. Keep certainty and open issue in English. Do not infer amounts."
)
PROPERTIES = {
    "candidate_id": {"type": "string", "enum": ["intake", "document_scope", "field_estimate", "field_minutes"]},
    "quote": {"type": "string"},
    "start": {"type": ["integer", "null"]},
    "end": {"type": ["integer", "null"]},
    "value": {"type": "number"},
    "unit": {"type": "string"},
    "kind": {"type": "string"},
    "open_issue": {"type": "string"},
}
SCHEMA = {
    "type": "object", "additionalProperties": False, "required": ["candidates"],
    "properties": {"candidates": {"type": "array", "minItems": 4, "maxItems": 4,
        "items": {"type": "object", "additionalProperties": False,
                  "required": list(PROPERTIES), "properties": PROPERTIES}}},
}


def request():
    transcript = TRANSCRIPT.read_text(encoding="utf-8")
    frozen = read_json(CASE / "freeze.json")
    if file_hash(TRANSCRIPT) != frozen["files"]["transcripts/02-02.txt"]:
        raise ValueError("La transcripción no coincide con la congelación")
    return {
        "contract": CONTRACT, "transcript_sha256": sha(transcript.encode()),
        "invoke": ["claude", "-p", "--model", "sonnet", "--output-format", "json",
                   "--json-schema", "--tools", "", "--no-session-persistence",
                   "--setting-sources", "", "--strict-mcp-config"],
        "prompt": PROMPT, "schema": SCHEMA,
    }, transcript


def locate(answer, transcript):
    checked = []
    if set(answer) != {"candidates"}:
        raise ValueError("Forma inesperada en la respuesta")
    ids = [row["candidate_id"] for row in answer["candidates"]]
    if len(ids) != 4 or set(ids) != set(PROPERTIES["candidate_id"]["enum"]):
        raise ValueError("Faltan candidatos o hay IDs repetidos")
    for row in answer["candidates"]:
        if set(row) != set(PROPERTIES) or isinstance(row["value"], bool):
            raise ValueError("Candidato fuera del contrato")
        quote = row["quote"]
        start = transcript.find(quote)
        if start < 0 or not quote or "\n" in quote or transcript.find(quote, start + 1) >= 0:
            raise ValueError(f"Cita ausente o ambigua: {row['candidate_id']}")
        line = transcript[transcript.rfind("\n", 0, start) + 1:start]
        if not line.startswith("[00:"):
            raise ValueError("La cita debe provenir de una intervención")
        end = start + len(quote)
        checked.append({
            **row, "start": start, "end": end,
            "offsets_as_proposed_match": (row["start"], row["end"]) == (start, end),
            "source": "transcripts/02-02.txt",
            "verification": "comprobación automática",
        })
    return checked


def apply_review(candidates, transcript, review):
    records = review["dispositions"] if isinstance(review, dict) else review
    by_id = {row["candidate_id"]: row for row in records}
    if len(by_id) != len(records) or set(by_id) != {row["candidate_id"] for row in candidates}:
        raise ValueError("Se exige exactamente una disposición por candidato")
    from datetime import date
    reviewed = []
    for candidate in candidates:
        row = by_id[candidate["candidate_id"]]
        start, end = candidate["start"], candidate["end"]
        if transcript[start:end] != candidate["quote"]:
            raise ValueError("El tramo de revisión no coincide")
        if row["author"] != AUTH or not row["reason"].strip():
            raise ValueError("Autor o motivo de revisión inválido")
        date.fromisoformat(row["date"][:10])
        if row.get("start", start) != start or row.get("end", end) != end:
            raise ValueError("Offsets de revisión inválidos")
        decision = row["disposition"]
        if decision not in {"accept", "correct", "reject", "pending"}:
            raise ValueError("Disposición desconocida")
        if decision == "correct":
            detail = row.get("corrected_value")
            corrected = detail if isinstance(detail, dict) else {"value": detail}
            if set(corrected) - {"value", "unit", "open_issue"}:
                raise ValueError("Campos de corrección desconocidos")
        else:
            corrected = {}
        if decision == "correct" and (
            corrected.get("value") is None or isinstance(corrected["value"], bool)
            or not isinstance(corrected["value"], (int, float))
        ):
            raise ValueError("La corrección requiere un valor numérico")
        value = (candidate["value"] if decision == "accept" else
                 corrected["value"] if decision == "correct" else None)
        reviewed.append({
            **candidate, **corrected, "proposed_value": candidate["value"], "value": value,
            "proposed_open_issue": candidate["open_issue"],
            "review": row, "review_label": "revisión del equipo del curso",
        })
    return reviewed


def prepare_review(candidates, request_hash):
    lines = [
        "# D1 · cotejo solicitado", "", f"Huella de solicitud: {request_hash}", "",
        "Fuente: cases/briarwell/transcripts/02-02.txt. Offsets de caracteres [inicio, fin).",
        "Presentar candidate_id, disposition, corrected_value (si aplica), reason, author y date.",
        'La raíz puede ser una lista o {"dispositions": [...]}.',
        'Autor: "equipo del curso (lead)". Fecha ISO. Luego crear .coord/d1-review-done.',
        "",
    ]
    for row in candidates:
        lines.append(f"- {row['candidate_id']} [{row['start']}, {row['end']}): "
                     f"{row['value']} {row['unit']} · {row['quote']}")
    write_text(ROOT / ".coord/d1-review-needed", "\n".join(lines) + "\n")


def run(mode, output, *, notify=False):
    request_doc, transcript = request()
    request_hash = sha(json.dumps(request_doc, sort_keys=True).encode())
    response_path = ART / "D1/cache" / f"{request_hash}.json"
    cache_hit = response_path.exists()
    if cache_hit:
        saved = read_json(response_path)
        if saved["request_hash"] != request_hash or saved["request"] != request_doc:
            raise ValueError("La respuesta guardada no corresponde a la solicitud")
    elif mode == "live":
        # La reserva exclusiva impide dos llamadas simultáneas para este insumo.
        response_path.parent.mkdir(parents=True, exist_ok=True)
        lock = response_path.with_suffix(".lock")
        with lock.open("x", encoding="utf-8"):
            pass
        try:
            if response_path.exists():
                saved = read_json(response_path)
                cache_hit = True
            else:
                saved = {**extract(transcript, PROMPT, SCHEMA), "request": request_doc,
                         "request_hash": request_hash, "utc": now(), "redaction_version": 1}
                # La respuesta se conserva incluso si una cita necesita corrección.
                write_json(response_path, saved)
        finally:
            lock.unlink()
    else:
        raise FileNotFoundError("Falta la respuesta real guardada para 2.2")
    checked = locate(saved["structured_output"], transcript)
    if notify and not REVIEW.is_file():
        prepare_review(checked, request_hash)
    write_json(output / "saved-response.json", saved)
    write_json(output / "candidates.json", checked)
    write_text(output / "transcript.txt", transcript)
    print(f"Claude Code, suscripción · {saved['model_id']}")
    print(f"{'reproducción guardada' if cache_hit else 'corrida guardada'} · {len(checked)} propuestas")
    for row in checked:
        print(f"comprobación automática · {row['candidate_id']} [{row['start']}, {row['end']})")
    control = {"label": "control didáctico", "quote": "The intake is guaranteed at a fixed price.",
               "exists": "The intake is guaranteed at a fixed price." in transcript}
    if control["exists"]:
        raise ValueError("La cita del control ya aparece en la transcripción")
    write_json(output / "didactic-control.json", control)
    reviewed = []
    if REVIEW.is_file():
        review_doc = read_json(REVIEW)
        if isinstance(review_doc, dict) and review_doc.get("request_hash", request_hash) != request_hash:
            raise ValueError("El cotejo no corresponde a la solicitud")
        reviewed = apply_review(checked, transcript, review_doc)
        write_json(output / "reviewed-catalog.json", {
            "version": f"{request_hash[:12]}-{file_hash(REVIEW)[:12]}", "rows": reviewed,
        })
        print(f"revisión del equipo del curso · {len(reviewed)} disposiciones")
    elif mode == "review":
        raise FileNotFoundError("Faltan disposiciones del lead")
    return {"request_hash": request_hash, "provider": "Claude Code, suscripción",
            "model_id": saved["model_id"], "cache_hit": cache_hit,
            "candidates": len(checked), "reviews": len(reviewed),
            "approved_or_corrected": sum(row["value"] is not None for row in reviewed)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["live", "replay", "review"])
    parser.add_argument("--notify-lead", action="store_true")
    parser.add_argument("--output", default="artifacts/D1")
    args = parser.parse_args()
    try:
        run(args.mode, ROOT / args.output, notify=args.notify_lead)
    except (RuntimeError, ValueError, FileNotFoundError) as exc:
        parser.exit(1, f"D1 pendiente: {exc}\n")


if __name__ == "__main__":
    main()
