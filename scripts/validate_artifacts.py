"""Comprueba las dieciséis capturas, su espejo y las fuentes congeladas."""
from __future__ import annotations

import os
from pathlib import Path
import re

from assessment_toolkit.capture import CAPTURES, verify_acl
from assessment_toolkit.case import verify_frozen
from assessment_toolkit.io import ART, ROOT, file_hash, file_map, read_json, sha
from assessment_toolkit.lessons import LESSONS, SCREENS
from assessment_toolkit.reconcile import pdf

CLAUDE_EXCLUDED = {"total_cost_usd", "modelUsage", "usage", "session_id", "duration_ms", "duration_api_ms"}


def check_saved_keys(item):
    if isinstance(item, dict):
        if CLAUDE_EXCLUDED & item.keys():
            raise ValueError("La respuesta conserva telemetría de Claude")
        for value in item.values():
            check_saved_keys(value)
    elif isinstance(item, list):
        for value in item:
            check_saved_keys(value)


def validate(root):
    frozen = verify_frozen()
    index = (root / "INDEX.md").read_text(encoding="utf-8")
    lessons = {path.name for path in root.glob("asm-*") if path.is_dir()}
    if lessons != LESSONS.keys():
        raise ValueError("Cantidad o identificadores de capturas incorrectos")
    for ident, (demo, *_remaining) in LESSONS.items():
        folder = root / ident
        for path in [folder, *[item for item in folder.rglob("*") if item.is_dir()]]:
            verify_acl(path)
        run = read_json(folder / "run.json")
        manifest = read_json(folder / "manifest.json")
        found = file_map(folder, ("manifest.json",))
        digest = sha("".join(f"{path}\t{value}\n" for path, value in found.items()).encode())
        if (digest != manifest["sha256"] or found != manifest["files"]
                or manifest["lesson"] != ident or run["lesson"] != ident):
            raise ValueError(f"{ident}: huella o inventario distinto")
        required = {"command.txt", "stdout.txt", "stderr.txt", "stdout.ansi", "run.json"}
        if not required <= found.keys():
            raise ValueError(f"{ident}: faltan archivos de captura")
        if run["demo"] != demo or run["state"] != "final" or run["case_sha256"] != frozen["sha256"]:
            raise ValueError(f"{ident}: captura pendiente o versión desactualizada")
        if not 3 <= len(run["values"]) <= 6 or not (folder / "stdout.txt").stat().st_size:
            raise ValueError(f"{ident}: falta evidencia o valores para voz")
        names = {key.lower() for key in found}
        if not {key.lower() for key in SCREENS.get(ident, {})} <= names:
            raise ValueError(f"{ident}: faltan imágenes o PDF de escena")
        if f"]({ident}/run.json)" not in index or manifest["sha256"] not in index:
            raise ValueError(f"{ident}: INDEX no señala su huella o su ruta")
        if ident == "asm-2-2":
            saved = read_json(folder / "saved-response.json")
            check_saved_keys(saved)
            if not run["cache_hit"] or run["model_id"] != saved["model_id"]:
                raise ValueError("D1 no acredita la respuesta guardada")
        if (folder / "command.txt").read_text(encoding="utf-8").strip() != run["command"]:
            raise ValueError(f"{ident}: comando distinto entre archivos")
    for link in re.findall(r"\]\((asm-[^\s)]+)\)", index):
        if not (root / link).is_file():
            raise ValueError(f"Enlace roto en INDEX: {link}")


def main():
    validate(CAPTURES)
    studio = os.getenv("COURSE_STUDIO_ASSETS", "").strip()
    if studio:
        target = Path(studio)
        validate(target)
        for ident in LESSONS:
            if file_hash(CAPTURES / ident / "manifest.json") != file_hash(target / ident / "manifest.json"):
                raise ValueError(f"Espejo editorial diferente para {ident}")
    for folder in [*(ART / name for name in ("D1", "D2", "D3", "D4", "D5", "D6", "D7", "D8")),
                   ROOT / "templates", ROOT / "downloads"]:
        verify_acl(folder)
    for section in range(1, 8):
        pdf(ROOT / f"downloads/seccion-{section}/sumario.pdf", 2)
    print("Capturas · 16 paquetes finales, índice, ACL y siete sumarios comprobados.")


if __name__ == "__main__":
    main()
