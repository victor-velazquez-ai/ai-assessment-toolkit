"""Comprobación offline de lógica, evidencia y entrega final."""
from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    env = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}
    tasks = [
        ("Pruebas", ["-m", "pytest"]),
        ("Realismo", ["scripts/check_repeated_sentences.py"]),
        ("Confidencialidad del paquete", ["scripts/check_public.py"]),
        ("Manifiestos y capturas", ["scripts/validate_artifacts.py"]),
        ("Números vigentes de D8", ["-m", "assessment_toolkit", "check-delivery", "--verify-only"]),
    ]
    uv = env.get("COURSE_UV") or env.get("UV")
    if uv:
        env.setdefault("UV_PYTHON_DOWNLOADS", "never")
        env.setdefault("UV_CACHE_DIR", str(ROOT / ".cache/uv"))
        env.setdefault("UV_PYTHON", sys.executable)
        subprocess.run([uv, "lock", "--check", "--offline"], cwd=ROOT, env=env, check=True)
    for name, args in tasks:
        print(name, flush=True)
        subprocess.run([sys.executable, *args], cwd=ROOT, env=env, check=True)
    print("Check offline completo.")


if __name__ == "__main__":
    main()
