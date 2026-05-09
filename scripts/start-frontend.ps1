$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$FrontendDir = Join-Path $Root "frontend"

$Host.UI.RawUI.WindowTitle = "YOLO菜谱系统 - 前端"
Set-Location $FrontendDir

if (-not (Test-Path (Join-Path $FrontendDir "node_modules"))) {
    Write-Host "[错误] 未找到 node_modules。" -ForegroundColor Red
    Write-Host "请先运行 2-启动项目.bat 安装前端依赖。"
    Read-Host "按回车退出"
    exit 1
}

Write-Host "前端启动中：http://127.0.0.1:5173" -ForegroundColor Cyan
npm run dev -- --host 127.0.0.1

Write-Host ""
Write-Host "前端进程已退出。"
Read-Host "按回车关闭窗口"
