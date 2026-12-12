"""Paquetes por lección, con salida original, huellas y espejo opcional."""
from __future__ import annotations

from importlib.metadata import version
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
from contextlib import contextmanager
from uuid import uuid4
import time

from .io import ART, CASE, ROOT, file_map, now, read_json, sha, write_json, write_text
from .lessons import LESSONS

CAPTURES = ART / "captures"
PREFIX = "uv run --offline --locked --no-python-downloads python -m assessment_toolkit"
BOOKS = {"D3": "prioridades", "D4": "preparacion", "D6": "inversion", "D7": "sensibilidad"}


def git(*args):
    env = {**os.environ, "GIT_OPTIONAL_LOCKS": "0"}
    return subprocess.run(["git", *args], cwd=ROOT, env=env, capture_output=True, text=True, check=False)


def git_info():
    try:
        commit, status = git("rev-parse", "HEAD"), git("status", "--porcelain")
        return {"commit": commit.stdout.strip() if commit.returncode == 0 else "uncommitted",
                "dirty": bool(status.stdout) or status.returncode != 0 or commit.returncode != 0}
    except OSError:
        return {"commit": "uncommitted", "dirty": True}


def versions(ident):
    result = {"python": ".".join(map(str, sys.version_info[:3])), "sqlite": sqlite3.sqlite_version}
    for name in ("assessment-toolkit", "openpyxl", "python-pptx", "lxml", "Pillow", "pytest"):
        result[name] = version(name)
    uv = os.getenv("UV")
    if uv:
        result["uv"] = subprocess.run([uv, "--version"], capture_output=True, text=True,
                                     check=True).stdout.strip()
    receipt = ART / "host-export.json"
    if LESSONS[ident][3] and receipt.is_file():
        result.update(read_json(receipt)["versions"])
    if ident == "asm-2-2":
        response = read_json(ART / "D1/saved-response.json")
        result["claude_cli"] = response["cli_version"]
    return result


def extra_files(ident):
    demo = LESSONS[ident][0]
    if demo in BOOKS and ident != "asm-1-1":
        stem = BOOKS[demo]
        names = [f"{stem}.xlsx", f"{stem}-recalculated.xlsx", "office-check.json"]
        if demo == "D6":
            names += ["plan-cash.png"]
        if demo == "D7":
            names += ["scenario-cash.png"]
        if demo == "D4":
            names += ["mapa.typ", "mapa.png"]
        return {name: ART / demo / name for name in names}
    if ident == "asm-5-1":
        return {name: ART / "D5" / name for name in ("arquitectura.typ", "arquitectura.png")}
    if ident not in {"asm-7-1", "asm-7-2"}:
        return {}
    base = ART / "D8"
    names = [
        "decision.json", "claims.json", "informe.typ", "informe.pdf", "decision.pptx", "decision.pdf",
        "speaker-notes.md", "decision-record-v1.json", "decision-record-v2.json", "handoff.json",
        "delivery-check.json",
    ]
    files = {name: base / name for name in names}
    for path in [*base.glob("pagina-*.png"), *(base / "laminas").glob("*.PNG"), *(base / "laminas").glob("*.png")]:
        files[path.relative_to(base).as_posix()] = path
    if ident == "asm-7-1":
        changed = base / "month25"
        paths = [changed / name for name in names[:-2] if not name.startswith("decision-record")]
        paths.extend(changed.glob("pagina-*.png"))
        paths.extend((changed / "laminas").glob("*.[pP][nN][gG]"))
        files.update({path.relative_to(base).as_posix(): path for path in paths})
    return files


def status(ident):
    _demo, _title, _labels, gates = LESSONS[ident]
    for name in gates:
        if name == "Typst":
            path = {
                "asm-4-1": ART / "D4/mapa.png", "asm-5-1": ART / "D5/arquitectura.png",
                "asm-7-1": ART / "D8/delivery-check.json",
            }[ident]
        else:
            path = ART / name / ("delivery-check.json" if name == "D8" else "office-check.json")
        if not path.is_file():
            return "provisional"
    return "final"


def build(ident, target=None):
    demo, title, labels, _gates = LESSONS[ident]
    target = target or CAPTURES / ident
    target.parent.mkdir(parents=True, exist_ok=True)
    command = f"{PREFIX} lesson {ident}"
    if target != CAPTURES / ident:
        command += " --capture-dir " + subprocess.list2cmdline([target.relative_to(ROOT).as_posix()])
    started, utc = time.perf_counter(), now()
    with inherited_stage(target.parent, ident) as stage:
        env = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}
        process = subprocess.run(
            [sys.executable, "-m", "assessment_toolkit", "_lesson", ident, str(stage)], cwd=ROOT,
            env=env, capture_output=True, check=False,
        )
        (stage / "stdout.txt").write_bytes(process.stdout)
        (stage / "stderr.txt").write_bytes(process.stderr)
        (stage / "stdout.ansi").write_bytes(process.stdout)
        write_text(stage / "command.txt", command + "\n")
        if process.returncode:
            sys.stderr.buffer.write(process.stderr)
            raise RuntimeError(f"Falló la captura {ident}")
        for name, path in extra_files(ident).items():
            if path.is_file():
                dest = stage / name
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(path, dest)
        facts = read_json(stage / "lesson-values.json")
        (stage / "lesson-values.json").unlink()
        freeze = read_json(CASE / "freeze.json")
        case = read_json(CASE / "manifest.json")
        write_json(stage / "run.json", {
            "lesson": ident, "demo": demo, "title": title, "command": command,
            "state": status(ident), "labels": list(labels), "utc": utc,
            "duration_seconds": round(time.perf_counter() - started, 4),
            "duration_basis": "local lesson replay or view generation",
            "case_version": case["version"], "case_sha256": freeze["sha256"],
            "data_hashes": freeze["measurement_sources"], "git": git_info(),
            "versions": versions(ident), **facts,
        })
        package = file_map(stage)
        digest = sha("".join(f"{path}\t{value}\n" for path, value in package.items()).encode())
        write_json(stage / "manifest.json", {"lesson": ident, "sha256": digest, "files": package})
        replace(stage, target)
    studio = os.getenv("COURSE_STUDIO_ASSETS", "").strip()
    if studio:
        replace(target, Path(studio).resolve() / ident)
    sys.stdout.buffer.write(process.stdout)
    return target


def replace(source, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    with inherited_stage(target.parent, "copy") as scratch:
        stage = scratch / "new"
        previous = scratch / "previous"
        stage.mkdir()
        shutil.copytree(source, stage, dirs_exist_ok=True, copy_function=shutil.copyfile)
        verify_acl(stage)
        if target.exists():
            target.rename(previous)
        try:
            stage.rename(target)
            verify_acl(target)
        except OSError:
            if previous.exists():
                previous.rename(target)
            raise

@contextmanager
def inherited_stage(parent, prefix):
    # En Windows, mkdir con el modo predeterminado hereda la ACL de entrega.
    root = parent.resolve()
    path = root / f".asm-{prefix}-{uuid4().hex}"
    path.mkdir()
    try:
        yield path
    finally:
        if path.resolve().parent != root or path.is_symlink():
            raise RuntimeError("Carpeta temporal fuera del destino de captura")
        shutil.rmtree(path)


def verify_acl(path):
    if os.name != "nt":
        return
    result = subprocess.run(["icacls", str(path)], capture_output=True, check=False)
    if result.returncode or b"(I)" not in result.stdout:
        raise RuntimeError(f"La carpeta de captura no heredó permisos: {path.name}")