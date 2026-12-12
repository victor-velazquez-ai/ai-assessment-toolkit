# Ejecutar en la sesión de escritorio, con Office y Typst instalados.
param([switch]$IncludeTypst, [switch]$DryRun)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$charts = Get-Content -LiteralPath (Join-Path $root "cases/charts.json") -Raw | ConvertFrom-Json
$files = [ordered]@{
    D3 = "prioridades"
    D4 = "preparacion"
    D6 = "inversion"
    D7 = "sensibilidad"
}
$decks = @("artifacts/D8", "artifacts/D8/month25")
$typstSources = @("artifacts/D4/mapa.typ", "artifacts/D5/arquitectura.typ") + ($decks | ForEach-Object { "$_/informe.typ" })
$paths = ($files.GetEnumerator() | ForEach-Object { "artifacts/$($_.Key)/$($_.Value).xlsx" }) + ($decks | ForEach-Object { "$_/decision.pptx" })
if ($IncludeTypst) { $paths += $typstSources }
foreach ($path in $paths) {
    if (!(Test-Path -LiteralPath (Join-Path $root $path) -PathType Leaf)) { throw "Falta $path" }
}
if ($DryRun) { $paths; return }

$lock = $env:COURSE_HEAVY_LOCK
if (!$lock) { throw "Defina COURSE_HEAVY_LOCK con el candado compartido del host." }
$info = Get-CimInstance Win32_OperatingSystem
$freeMb = [math]::Round($info.FreePhysicalMemory / 1024)
$initialUse = [math]::Round(100 * (1 - $info.FreePhysicalMemory / $info.TotalVisibleMemorySize), 2)
if ($freeMb -le 2000 -or $initialUse -gt 88) { throw "Memoria del host: $freeMb MB libres, $initialUse por ciento en uso" }
if ((Test-Path -LiteralPath $lock) -and ((Get-Date) - (Get-Item -LiteralPath $lock).LastWriteTime).TotalMinutes -gt 30) {
    Remove-Item -LiteralPath $lock
}
$owner = [IO.File]::Open($lock, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write, [IO.FileShare]::Read)
$timer = [Diagnostics.Stopwatch]::StartNew()
$versions = [ordered]@{}
$exports = [ordered]@{}
$exportTimes = [ordered]@{}

function Confirm-Chart($Book, $Spec, $Directory) {
    $sheet = $Book.Worksheets.Item([string]$Spec.sheet)
    $objects = $sheet.ChartObjects()
    if ($objects.Count -ne 1) { throw "Cantidad de gráficos en $($Spec.sheet): $($objects.Count)" }
    $chart = $objects.Item(1).Chart
    if (!$chart.HasTitle -or [string]$chart.ChartTitle.Text -cne [string]$Spec.title) {
        throw "Título de gráfico incorrecto en $($Spec.sheet)"
    }
    $series = $chart.SeriesCollection()
    if ($series.Count -ne $Spec.series.Count) { throw "Cantidad de series incorrecta" }
    for ($i = 1; $i -le $series.Count; $i++) {
        $actual = [string]$series.Item($i).Name
        if ($actual.StartsWith("=")) { $actual = [string]$sheet.Evaluate($actual) }
        if ($actual -cne [string]$Spec.series[$i - 1]) { throw "Serie ${i}: $actual" }
    }
    $png = Join-Path $Directory $Spec.file
    if (!$chart.Export($png, "PNG")) { throw "No se exportó $($Spec.file)" }
}

function Compile-Typst($Executable, [string[]]$Arguments) {
    & $Executable @Arguments
    if ($LASTEXITCODE -ne 0) { throw "Typst terminó con $LASTEXITCODE" }
}

try {
    $bytes = [Text.Encoding]::UTF8.GetBytes("asm $PID")
    $owner.Write($bytes, 0, $bytes.Length)
    $owner.Dispose()
    $excel = New-Object -ComObject Excel.Application
    try {
        $excel.Visible = $false
        $excel.DisplayAlerts = $false
        $versions["excel"] = [string]$excel.Version
        foreach ($demo in $files.Keys) {
            $lap = [Diagnostics.Stopwatch]::StartNew()
            $dir = Join-Path $root "artifacts/$demo"
            $name = $files[$demo]
            $source = Join-Path $dir "$name.xlsx"
            $target = Join-Path $dir "$name-recalculated.xlsx"
            $book = $excel.Workbooks.Open($source, 0, $false)
            try {
                $excel.CalculateFullRebuild()
                $book.SaveAs($target, 51)
                $spec = $charts.PSObject.Properties[$demo]
                if ($spec) { Confirm-Chart $book $spec.Value $dir }
                $exports[$demo] = "$name-recalculated.xlsx"
            } finally { $book.Close($false) }
            $exportTimes[$demo] = $lap.Elapsed.TotalSeconds
        }
    } finally {
        $excel.Quit()
        [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($excel)
    }
    $ppt = New-Object -ComObject PowerPoint.Application
    try {
        $versions["powerpoint"] = [string]$ppt.Version
        foreach ($entry in $decks) {
            $lap = [Diagnostics.Stopwatch]::StartNew()
            $dir = Join-Path $root $entry
            $images = Join-Path $dir "laminas"
            [void][IO.Directory]::CreateDirectory($images)
            Get-ChildItem -LiteralPath $images -Filter "*.png" -File | Remove-Item
            $presentation = $ppt.Presentations.Open((Join-Path $dir "decision.pptx"), -1, 0, 0)
            try {
                $presentation.Export($images, "PNG", 1920, 1080)
                $presentation.SaveAs((Join-Path $dir "decision.pdf"), 32)
                $exports[$entry] = $presentation.Slides.Count
            } finally { $presentation.Close() }
            $exportTimes[$entry] = $lap.Elapsed.TotalSeconds
        }
    } finally {
        $ppt.Quit()
        [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($ppt)
    }
    if ($IncludeTypst) {
        $typst = if ($env:COURSE_TYPST_EXE) { $env:COURSE_TYPST_EXE } else { "typst" }
        $versions["typst"] = [string](& $typst --version)
        $lap = [Diagnostics.Stopwatch]::StartNew()
        Push-Location $root
        try {
            Compile-Typst $typst @("compile", "--format", "png", "--ppi", "144", "artifacts/D4/mapa.typ", "artifacts/D4/mapa.png")
            Compile-Typst $typst @("compile", "--format", "png", "--ppi", "144", "artifacts/D5/arquitectura.typ", "artifacts/D5/arquitectura.png")
            foreach ($entry in $decks) {
                Get-ChildItem -LiteralPath (Join-Path $root $entry) -Filter "pagina-*.png" -File | Remove-Item
                Compile-Typst $typst @("compile", "--root", ".", "$entry/informe.typ", "$entry/informe.pdf")
                Compile-Typst $typst @("compile", "--root", ".", "--format", "png", "--ppi", "144", "$entry/informe.typ", "$entry/pagina-{p}.png")
            }
            $exports["typst"] = "PDF and PNG"
        } finally { Pop-Location }
        $exportTimes["typst"] = $lap.Elapsed.TotalSeconds
    }
    $last = Get-CimInstance Win32_OperatingSystem
    $receipt = [ordered]@{
        utc = [DateTime]::UtcNow.ToString("o")
        total_seconds = $timer.Elapsed.TotalSeconds
        start_free_mb = $freeMb
        start_used_percent = $initialUse
        end_used_percent = [math]::Round(100 * (1 - $last.FreePhysicalMemory / $last.TotalVisibleMemorySize), 2)
        versions = $versions
        exports = $exports
        export_seconds = $exportTimes
    }
    $json = ($receipt | ConvertTo-Json -Depth 5) -replace "`r`n", "`n"
    [IO.File]::WriteAllText((Join-Path $root "artifacts/host-export.json"), $json + "`n", [Text.UTF8Encoding]::new($false))
    [IO.File]::WriteAllText((Join-Path $root ".coord/office-done"), "Office export completed`n", [Text.UTF8Encoding]::new($false))
} finally {
    $owner.Dispose()
    Remove-Item -LiteralPath $lock
}
