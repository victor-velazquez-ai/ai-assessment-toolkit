"""Índice de producción desde los 16 manifiestos de captura."""
from __future__ import annotations

import os
from pathlib import Path

from assessment_toolkit.capture import CAPTURES
from assessment_toolkit.io import read_json, write_text
from assessment_toolkit.lessons import LESSONS, SCREENS


def decimal(value):
    if isinstance(value, bool):
        return "sí" if value else "no"
    if isinstance(value, int):
        return f"{value:,}".replace(",", ".")
    if isinstance(value, float):
        return f"{value:,.8f}".rstrip("0").rstrip(".").translate(str.maketrans(",.", ".,"))
    return str(value)


def write_index(root):
    details = [
        "# AI Assessments · evidencia de producción", "",
        "Los rótulos forman parte de la evidencia. Pronunciación del caso en voz [Briarwell|bráieruel].",
        "", "| Lección | Captura | Estado | SHA-256 del paquete |",
        "|---|---|---|---|",
    ]
    sections = []
    for ident in LESSONS:
        folder = root / ident
        data = read_json(folder / "run.json")
        manifest = read_json(folder / "manifest.json")
        details.append(f"| {ident} · {data['title']} | [{ident}]({ident}/run.json) | "
                       f"{data['state']} | `{manifest['sha256']}` |")
        versions = " · ".join(f"{key} {value}" for key, value in data["versions"].items())
        sections += [f"## {ident} · {data['title']}", "",
                     f"Demo {data['demo']} · UTC {data['utc']} · caso {data['case_version']} · `{data['case_sha256']}`.",
                     "", f"`{data['command']}`", "", versions, ""]
        if data.get("model_id"):
            sections += [f"{data['provider']} · `{data['model_id']}` · "
                         f"[respuesta guardada]({ident}/saved-response.json).", ""]
        labels = ", ".join(f"«{label}»" for label in data["labels"])
        if labels:
            sections += [f"Rótulos en escena {labels}.", ""]
        sections += ["| Indicador | Pantalla | Voz aproximada | Unidad |", "|---|---:|---:|---|"]
        sections += [f"| {val['label']} | {decimal(val['exact'])} | {decimal(val['voice'])} | {val['unit']} |"
                     for val in data["values"]]
        sections.append("")
        by_name = {path.lower(): path for path in manifest["files"]}
        for expected, description in SCREENS.get(ident, {}).items():
            if expected.lower() in by_name:
                path = by_name[expected.lower()]
                sections.append(f"- {description}. [{Path(path).name}]({ident}/{path})")
        sections += [f"- [Comando registrado]({ident}/command.txt) · [Manifiesto]({ident}/manifest.json) · "
                     f"[Salida]({ident}/stdout.txt).", ""]
    write_text(root / "INDEX.md", "\n".join([*details, "", *sections]))


def main():
    write_index(CAPTURES)
    studio = os.getenv("COURSE_STUDIO_ASSETS", "").strip()
    if studio:
        write_index(Path(studio))
    print("INDEX · 16 lecciones.")


if __name__ == "__main__":
    main()
