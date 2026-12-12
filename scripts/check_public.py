"""Busca material privado y metadatos inesperados en el paquete publicable."""
from pathlib import Path
import re
from zipfile import ZipFile

from assessment_toolkit.io import ROOT

WORD = re.compile(r"(?i)\b(assistant|model|prompt|llm|test|fixture|synthetic|fake)\b")
LOCAL = re.compile(rb"(?i)(?:[A-Z]:[\\/]+Users[\\/]|file:/+[A-Z]:|/" rb"home/[^/\s]+/|sk-[A-Za-z0-9_-]{24,})")
TEXT = {".md", ".txt", ".csv", ".json", ".typ", ".toml", ".lock", ".sql", ".py", ".ps1", ".ansi"}
SAFE_AUTHORS = {b"", b"Briarwell Equipment Services", b"openpyxl", b"XlsxWriter"}
OFFICE = {".xlsx", ".pptx"}


def check_root():
    for folder in ("cases", "src", "scripts", "tests", "queries", "templates", "downloads", "artifacts"):
        for path in (ROOT / folder).rglob("*"):
            if not path.is_file() or "__pycache__" in path.parts:
                continue
            yield path


def main():
    failures = []
    for path in check_root():
        rel = path.relative_to(ROOT).as_posix()
        if path.suffix in TEXT and LOCAL.search(path.read_bytes()):
            failures.append(f"{rel} · ruta local o clave")
        if path.suffix in OFFICE:
            with ZipFile(path) as zip_file:
                for name in zip_file.namelist():
                    if not name.endswith((".xml", ".rels")):
                        continue
                    data = zip_file.read(name)
                    if LOCAL.search(data):
                        failures.append(f"{rel} / {name} · referencia local")
                    if name == "docProps/core.xml":
                        owners = re.findall(rb"<(?:[a-z]+:)?(?:lastModifiedBy|creator)>([^<]*)<", data)
                        if set(owners) - SAFE_AUTHORS:
                            failures.append(f"{rel} · metadato de autoría")
        if rel.startswith(("cases/briarwell/transcripts/", "cases/briarwell/poc/documents/")) and path.suffix == ".txt":
            text = path.read_text(encoding="utf-8")
            for line in text.splitlines():
                if ("/documents/" in rel or line.startswith("[")) and WORD.search(line):
                    failures.append(f"{rel} · palabra ajena al relato")
    if failures:
        raise ValueError("\n".join(failures))
    print("Paquete público · textos, relaciones y metadatos comprobados.")


if __name__ == "__main__":
    main()
