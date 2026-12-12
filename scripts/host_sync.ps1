# Ejecutar con las rutas del host en el entorno y en sesión con permiso al candado.
$ErrorActionPreference = "Stop"
$repo = Split-Path -Parent $PSScriptRoot
$env:UV_PYTHON_DOWNLOADS = "never"
$env:UV_CACHE_DIR = Join-Path $repo ".cache/uv"
if (!$env:COURSE_UV -or !$env:UV_PYTHON -or !$env:COURSE_HEAVY_LOCK) {
    throw "Defina COURSE_UV, UV_PYTHON y COURSE_HEAVY_LOCK."
}
$osInfo = Get-CimInstance Win32_OperatingSystem
$free = $osInfo.FreePhysicalMemory / 1024
$usage = 1 - $osInfo.FreePhysicalMemory / $osInfo.TotalVisibleMemorySize
if ($free -le 3000 -or $usage -gt 0.8) { throw "Memoria disponible insuficiente." }
$lock = $env:COURSE_HEAVY_LOCK
if ((Test-Path -LiteralPath $lock) -and ((Get-Date) - (Get-Item -LiteralPath $lock).LastWriteTime).TotalMinutes -gt 30) {
    Remove-Item -LiteralPath $lock
}
$handle = [IO.File]::Open($lock, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write, [IO.FileShare]::Read)
try {
    $bytes = [Text.Encoding]::UTF8.GetBytes("asm $PID")
    $handle.Write($bytes, 0, $bytes.Length)
    $handle.Dispose()
    Push-Location $repo
    try {
        & $env:COURSE_UV sync --locked --no-python-downloads --python $env:UV_PYTHON
        if ($LASTEXITCODE -ne 0) { throw "uv sync: $LASTEXITCODE" }
        Set-Content -LiteralPath ".coord/uv-done" -Value "uv sync completed" -Encoding UTF8
    } finally { Pop-Location }
} finally {
    $handle.Dispose()
    Remove-Item -LiteralPath $lock
}
