$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$VenvPython = Join-Path $Root ".venv\Scripts\python.exe"
$BackendApp = Join-Path $Root "backend\app.py"

$Host.UI.RawUI.WindowTitle = "YOLO菜谱系统 - 后端"
Set-Location $Root

if (-not (Test-Path $VenvPython)) {
    Write-Host "[错误] 未找到虚拟环境：$VenvPython" -ForegroundColor Red
    Write-Host "请先运行 2-启动项目.bat 安装依赖。"
    Read-Host "按回车退出"
    exit 1
}

Write-Host "后端启动中：http://127.0.0.1:5010" -ForegroundColor Cyan
& $VenvPython $BackendApp

Write-Host ""
Write-Host "后端进程已退出。"
Read-Host "按回车关闭窗口"
