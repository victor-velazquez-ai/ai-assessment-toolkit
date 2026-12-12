# Exportación Typst de los siete sumarios de dos páginas.
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$typst = if ($env:COURSE_TYPST_EXE) { $env:COURSE_TYPST_EXE } else { "typst" }
Push-Location $root
try {
    foreach ($index in 1..7) {
        $prefix = "downloads/seccion-$index/sumario"
        & $typst compile "$prefix.typ" "$prefix.pdf"
        if ($LASTEXITCODE -ne 0) { throw "Typst: sección $index" }
    }
    [IO.File]::WriteAllText((Join-Path $root ".coord/summaries-done"), "Seven summaries exported`n", [Text.UTF8Encoding]::new($false))
} finally { Pop-Location }
