$ErrorActionPreference = "Stop"
$Host.UI.RawUI.WindowTitle = "YOLO Recipe System - Env Check"

$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$BackendReq = Join-Path $Root "backend\requirements.txt"
$FrontendPkg = Join-Path $Root "frontend\package.json"

function Write-Title($Text) { Write-Host ""; Write-Host "==== $Text ====" -ForegroundColor Cyan }
function Write-Ok($Text)    { Write-Host "[OK] $Text" -ForegroundColor Green }
function Write-Bad($Text)   { Write-Host "[FAIL] $Text" -ForegroundColor Red }
function Write-Warn($Text)  { Write-Host "[WARN] $Text" -ForegroundColor Yellow }

function Get-PythonCmd {
    foreach ($c in @(@("py","-3"), @("python"), @("python3"))) {
        try {
            $out = & $c[0] $c[1..($c.Count-1)] --version 2>&1
            if ($LASTEXITCODE -eq 0 -and ($out -join " ") -match "Python\s+(\d+)\.(\d+)") {
                if ([int]$Matches[1] -gt 3 -or ([int]$Matches[1] -eq 3 -and [int]$Matches[2] -ge 8)) {
                    return @{ Display = ($c -join " "); Cmd = $c; Version = "$($Matches[1]).$($Matches[2])" }
                }
            }
        } catch {}
    }
    return $null
}

function Test-Port($Port) {
    $c = New-Object Net.Sockets.TcpClient
    try {
        $iar = $c.BeginConnect("127.0.0.1", $Port, $null, $null)
        if ($iar.AsyncWaitHandle.WaitOne(300, $false)) { $c.EndConnect($iar); return $true }
        return $false
    } catch { return $false } finally { $c.Close() }
}

$hasProblem = $false
Write-Host "YOLO Recipe System - Environment Check"
Write-Host "Project Directory: $Root"

Write-Title "Project Files"
if (Test-Path $BackendReq) { Write-Ok "Found backend\requirements.txt" } else { Write-Bad "Missing backend\requirements.txt"; $hasProblem = $true }
if (Test-Path $FrontendPkg) { Write-Ok "Found frontend\package.json" } else { Write-Bad "Missing frontend\package.json"; $hasProblem = $true }

Write-Title "Python"
$py = Get-PythonCmd
if ($py) { Write-Ok "Python $($py.Version): $($py.Display)" }
else {
    Write-Bad "Python 3.8+ not found"
    Write-Host "Download from: https://www.python.org/downloads/"
    Write-Host "(Make sure to check: Add Python to PATH)"
    $hasProblem = $true
}

Write-Title "Node.js and npm"
if (Get-Command node -ErrorAction SilentlyContinue) {
    $v = (& node --version) -replace "^v", ""
    $major = [int]($v.Split(".")[0])
    if ($major -ge 18) { Write-Ok "Node.js v$v" }
    else { Write-Bad "Node.js version too old v$v, need 18+ LTS"; $hasProblem = $true }
} else {
    Write-Bad "Node.js not found"; $hasProblem = $true
}
if (Get-Command npm -ErrorAction SilentlyContinue) {
    Write-Ok "npm $(& npm --version)"
} else {
    Write-Bad "npm not found"; $hasProblem = $true
}
if (-not (Get-Command node -ErrorAction SilentlyContinue) -or -not (Get-Command npm -ErrorAction SilentlyContinue)) {
    Write-Host "Download Node.js from: https://nodejs.org/"
}

Write-Title "Ports"
if (Test-Port 5010) { Write-Warn "Port 5010 is occupied (may be ignored if backend already running)" } else { Write-Ok "Port 5010 available" }
if (Test-Port 5173) { Write-Warn "Port 5173 is occupied (may be ignored if frontend already running)" } else { Write-Ok "Port 5173 available" }

Write-Title "Dependency Sources"
Write-Host "Python: https://pypi.tuna.tsinghua.edu.cn/simple"
Write-Host "Frontend: https://registry.npmmirror.com"

Write-Host ""
if ($hasProblem) {
    Write-Host "Result: Environment incomplete, please install required software and run this script again" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}
Write-Host "Result: Environment OK, can run 2-启动项目.bat" -ForegroundColor Green
Read-Host "Press Enter to exit"