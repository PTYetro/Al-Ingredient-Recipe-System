@echo off
chcp 65001 >nul
setlocal

cd /d "%~dp0"

if not exist "frontend\package.json" (
  echo [ERROR] Cannot find frontend\package.json.
  pause
  exit /b 1
)

where npm >nul 2>nul
if errorlevel 1 (
  echo [ERROR] npm was not found. Please install Node.js first.
  pause
  exit /b 1
)

if not exist "frontend\node_modules" (
  echo Installing frontend dependencies...
  pushd "frontend"
  call npm install --registry=https://registry.npmmirror.com
  if errorlevel 1 (
    popd
    echo [ERROR] Failed to install frontend dependencies.
    pause
    exit /b 1
  )
  popd
)

if not exist "backend\backend.exe" (
  echo backend.exe was not found. Packaging backend first...
  powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\package-backend.ps1"
  if errorlevel 1 (
    echo [ERROR] Failed to package backend.
    pause
    exit /b 1
  )
)

echo Starting desktop app...
pushd "frontend"
call npm run electron:preview
popd

endlocal
