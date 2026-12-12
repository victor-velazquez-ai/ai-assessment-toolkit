"""Adaptador del CLI de Claude Code para una extracción con suscripción."""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


def executable():
    appdata = os.getenv("APPDATA")
    choices = [
        os.getenv("COURSE_CLAUDE_EXE"),
        (Path(appdata) / "npm/node_modules/@anthropic-ai/claude-code/bin/claude.exe")
        if appdata else None,
        shutil.which("claude"),
    ]
    for choice in choices:
        if choice and Path(choice).is_file():
            return str(Path(choice).resolve())
    raise RuntimeError("Claude Code no está disponible")


def extract(transcript, prompt, schema):
    cli = executable()
    environment = {
        key: value for key, value in os.environ.items()
        if not key.upper().startswith(("ANTHROPIC_", "CLAUDE_CODE_", "CLAUDECODE", "OPENAI_"))
    }
    environment.update({"DISABLE_TELEMETRY": "1", "DISABLE_ERROR_REPORTING": "1"})
    command = [
        cli, "-p", prompt, "--model", "sonnet", "--output-format", "json",
        "--json-schema", json.dumps(schema, ensure_ascii=False), "--tools", "",
        "--no-session-persistence", "--setting-sources", "",
        "--settings", '{"disableAllHooks":true}',
        "--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}',
    ]
    try:
        with tempfile.TemporaryDirectory() as clean:
            version = subprocess.run(
                [cli, "--version"], cwd=clean, env=environment,
                capture_output=True, encoding="utf-8", timeout=20, check=True,
            ).stdout.strip()
            run = subprocess.run(
                command, cwd=clean, env=environment, input=transcript,
                capture_output=True, encoding="utf-8", timeout=120, check=True,
            )
    except (OSError, subprocess.SubprocessError) as exc:
        raise RuntimeError(f"Claude Code: {type(exc).__name__}; revisar sesión del host") from None
    payload = json.loads(run.stdout)
    answer = payload.get("structured_output")
    models = list((payload.get("modelUsage") or {}).keys())
    if not isinstance(answer, dict) or not models or payload.get("is_error"):
        raise RuntimeError("Claude Code no entregó respuesta estructurada e ID de modelo")
    # Sólo se conservan los campos de evidencia pública.
    return {"cli_version": version, "model_id": models[0], "structured_output": answer}
