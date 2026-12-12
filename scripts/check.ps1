# Atajo de Windows para validar el toolkit resuelto.
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$uv = if ($env:COURSE_UV) { $env:COURSE_UV } else { "uv" }
$env:UV_PYTHON_DOWNLOADS = "never"
$env:UV_CACHE_DIR = Join-Path $root ".cache/uv"
$env:PYTHONUTF8 = "1"
Push-Location $root
try {
    & $uv run --offline --locked --no-python-downloads python scripts/check.py
    $code = $LASTEXITCODE
} finally { Pop-Location }
exit $code
