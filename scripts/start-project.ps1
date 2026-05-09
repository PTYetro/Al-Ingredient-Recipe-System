param([switch]$SkipInstall)

$ErrorActionPreference = "Stop"
$Host.UI.RawUI.WindowTitle = "YOLO菜谱系统 - 启动项目"

$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$BackendDir = Join-Path $Root "backend"
$FrontendDir = Join-Path $Root "frontend"
$VenvDir = Join-Path $Root ".venv"
$BackendReq = Join-Path $BackendDir "requirements.txt"
$PipIndex = "https://pypi.tuna.tsinghua.edu.cn/simple"
$NpmRegistry = "https://registry.npmmirror.com"

function Write-Step($Text) { Write-Host ""; Write-Host "==== $Text ====" -ForegroundColor Cyan }
function Fail($Text) {
    Write-Host ""; Write-Host "[错误] $Text" -ForegroundColor Red
    Write-Host "请先运行 1-环境检测.bat，根据提示安装缺失环境。"
    Read-Host "按回车退出"; exit 1
}

function Get-PythonCmd {
    foreach ($c in @(@("py","-3"), @("python"), @("python3"))) {
        try {
            $out = & $c[0] $c[1..($c.Count-1)] --version 2>&1
            if ($LASTEXITCODE -eq 0 -and ($out -join " ") -match "Python\s+(\d+)\.(\d+)") {
                if ([int]$Matches[1] -gt 3 -or ([int]$Matches[1] -eq 3 -and [int]$Matches[2] -ge 8)) {
                    return $c
                }
            }
        } catch {}
    }
    return $null
}

Write-Host "YOLO智能菜谱推荐系统 - 启动项目"
Write-Host "项目目录：$Root"
Write-Host "前端地址：http://127.0.0.1:5173"
Write-Host "后端地址：http://127.0.0.1:5010"

$pyCmd = Get-PythonCmd
if (-not $pyCmd) { Fail "未检测到 Python 3.8+。" }
if (-not (Get-Command node -ErrorAction SilentlyContinue)) { Fail "未检测到 Node.js。" }
if (-not (Get-Command npm  -ErrorAction SilentlyContinue)) { Fail "未检测到 npm。" }

if (-not $SkipInstall) {
    Write-Step "创建/复用 Python 虚拟环境"
    if (-not (Test-Path $VenvDir)) {
        & $pyCmd[0] $pyCmd[1..($pyCmd.Count-1)] -m venv $VenvDir
        if ($LASTEXITCODE -ne 0) { Fail "创建虚拟环境失败。" }
    }
    $VenvPython = Join-Path $VenvDir "Scripts\python.exe"
    if (-not (Test-Path $VenvPython)) { Fail "找不到 venv Python：$VenvPython" }

    Write-Step "安装后端依赖（清华源）"
    & $VenvPython -m pip install --upgrade pip -i $PipIndex
    if ($LASTEXITCODE -ne 0) { Fail "升级 pip 失败。" }
    & $VenvPython -m pip install -r $BackendReq -i $PipIndex
    if ($LASTEXITCODE -ne 0) { Fail "后端依赖安装失败。" }

    Write-Step "安装前端依赖（npmmirror）"
    Push-Location $FrontendDir
    try {
        if (Test-Path (Join-Path $FrontendDir "package-lock.json")) {
            npm ci --registry=$NpmRegistry
        } else {
            npm install --registry=$NpmRegistry
        }
        if ($LASTEXITCODE -ne 0) { Fail "前端依赖安装失败。" }
    } finally { Pop-Location }
}

Write-Step "拉起前后端窗口"
$backendScript  = Join-Path $Root "scripts\start-backend.ps1"
$frontendScript = Join-Path $Root "scripts\start-frontend.ps1"

Start-Process powershell -ArgumentList @("-NoExit","-ExecutionPolicy","Bypass","-File",$backendScript)  -WorkingDirectory $Root
Start-Sleep -Seconds 3
Start-Process powershell -ArgumentList @("-NoExit","-ExecutionPolicy","Bypass","-File",$frontendScript) -WorkingDirectory $Root

Write-Host ""
Write-Host "已发出启动命令。" -ForegroundColor Green
Write-Host "浏览器访问：http://127.0.0.1:5173"
Write-Host "演示账号  ：admin / admin（管理员）  dietitian / 123456（营养师）  alice / 123456（普通）"
