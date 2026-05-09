$ErrorActionPreference = "Stop"
$Host.UI.RawUI.WindowTitle = "YOLO菜谱系统 - 环境检测"

$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$BackendReq = Join-Path $Root "backend\requirements.txt"
$FrontendPkg = Join-Path $Root "frontend\package.json"

function Write-Title($Text) { Write-Host ""; Write-Host "==== $Text ====" -ForegroundColor Cyan }
function Write-Ok($Text)    { Write-Host "[通过] $Text" -ForegroundColor Green }
function Write-Bad($Text)   { Write-Host "[缺失] $Text" -ForegroundColor Red }
function Write-Warn2($Text) { Write-Host "[提示] $Text" -ForegroundColor Yellow }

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
Write-Host "YOLO智能菜谱推荐系统 - 环境检测"
Write-Host "项目目录：$Root"

Write-Title "项目文件"
if (Test-Path $BackendReq) { Write-Ok "找到 backend\requirements.txt" } else { Write-Bad "找不到 backend\requirements.txt"; $hasProblem = $true }
if (Test-Path $FrontendPkg) { Write-Ok "找到 frontend\package.json" } else { Write-Bad "找不到 frontend\package.json"; $hasProblem = $true }

Write-Title "Python"
$py = Get-PythonCmd
if ($py) { Write-Ok "Python $($py.Version)：$($py.Display)" }
else {
    Write-Bad "未检测到 Python 3.8 或更高版本"
    Write-Host "下载地址：https://www.python.org/downloads/"
    Write-Host "（务必勾选 Add Python to PATH）"
    $hasProblem = $true
}

Write-Title "Node.js 和 npm"
if (Get-Command node -ErrorAction SilentlyContinue) {
    $v = (& node --version) -replace "^v", ""
    $major = [int]($v.Split(".")[0])
    if ($major -ge 18) { Write-Ok "Node.js v$v" }
    else { Write-Bad "Node.js 版本过低 v$v，需要 18+ LTS"; $hasProblem = $true }
} else {
    Write-Bad "未检测到 Node.js"; $hasProblem = $true
}
if (Get-Command npm -ErrorAction SilentlyContinue) {
    Write-Ok "npm $(& npm --version)"
} else {
    Write-Bad "未检测到 npm"; $hasProblem = $true
}
if (-not (Get-Command node -ErrorAction SilentlyContinue) -or -not (Get-Command npm -ErrorAction SilentlyContinue)) {
    Write-Host "Node.js 下载地址：https://nodejs.org/"
}

Write-Title "端口"
if (Test-Port 5010) { Write-Warn2 "5010 端口已被占用（如已启动后端可忽略）" } else { Write-Ok "5010 可用" }
if (Test-Port 5173) { Write-Warn2 "5173 端口已被占用（如已启动前端可忽略）" } else { Write-Ok "5173 可用" }

Write-Title "依赖下载源"
Write-Host "Python：https://pypi.tuna.tsinghua.edu.cn/simple"
Write-Host "前端  ：https://registry.npmmirror.com"

Write-Host ""
if ($hasProblem) {
    Write-Host "检测结果：环境不完整，请按提示装好后再运行 1-环境检测.bat" -ForegroundColor Red
    exit 1
}
Write-Host "检测结果：环境通过，可以运行 2-启动项目.bat" -ForegroundColor Green
