$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $PSScriptRoot
$python = Join-Path $root '.venv\Scripts\python.exe'
if (-not (Test-Path $python)) {
    throw '未找到 .venv，请先在项目根目录执行 uv sync --group dev'
}

$env:PYTHONPATH = Join-Path $root 'src'
Set-Location $root
& $python (Join-Path $root 'src\zzz_od\gui\app.py')
