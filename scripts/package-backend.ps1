$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$BackendDir = Join-Path $Root "backend"
$BuildDir = Join-Path $Root "build\backend"
$SpecDir = Join-Path $Root "build"
$OutputExe = Join-Path $BackendDir "backend.exe"
$VenvDir = Join-Path $Root ".venv"
$VenvPython = Join-Path $VenvDir "Scripts\python.exe"
$Requirements = Join-Path $BackendDir "requirements.txt"
$PipIndex = "https://pypi.tuna.tsinghua.edu.cn/simple"

function Get-SystemPython {
    foreach ($cmd in @(@("python"), @("py", "-3"), @("python3"))) {
        try {
            if ($cmd.Count -gt 1) {
                $out = & $cmd[0] $cmd[1..($cmd.Count - 1)] --version 2>&1
            } else {
                $out = & $cmd[0] --version 2>&1
            }
            if ($LASTEXITCODE -eq 0 -and ($out -join " ") -match "Python") {
                return ,$cmd
            }
        } catch {}
    }
    throw "Python 3.8+ was not found."
}

$systemPython = @(Get-SystemPython)
if (-not (Test-Path $VenvPython)) {
    Write-Host "Creating backend virtual environment..." -ForegroundColor Cyan
    if ($systemPython.Count -gt 1) {
        & $systemPython[0] $systemPython[1..($systemPython.Count - 1)] -m venv $VenvDir
    } else {
        & $systemPython[0] -m venv $VenvDir
    }
}

$python = @($VenvPython)
function Invoke-Python {
    param([string[]]$ExtraArgs)
    if ($python.Count -gt 1) {
        & $python[0] $python[1..($python.Count - 1)] @ExtraArgs
    } else {
        & $python[0] @ExtraArgs
    }
}

Write-Host "Installing/checking backend dependencies..." -ForegroundColor Cyan
Invoke-Python @("-m", "pip", "install", "--upgrade", "pip", "-i", $PipIndex)
Invoke-Python @("-m", "pip", "install", "-r", $Requirements, "-i", $PipIndex)

Write-Host "Installing/checking PyInstaller..." -ForegroundColor Cyan
Invoke-Python @("-m", "pip", "install", "pyinstaller", "-i", $PipIndex)

Write-Host "Packaging backend..." -ForegroundColor Cyan
Push-Location $BackendDir
try {
    Invoke-Python @(
        "-m", "PyInstaller",
        "--noconfirm",
        "--clean",
        "--onefile",
        "--name", "backend",
        "--distpath", $BackendDir,
        "--workpath", $BuildDir,
        "--specpath", $SpecDir,
        "app.py"
    )
} finally {
    Pop-Location
}

if (-not (Test-Path $OutputExe)) {
    throw "Backend package failed. Missing $OutputExe"
}

Write-Host "Backend package done: $OutputExe" -ForegroundColor Green
