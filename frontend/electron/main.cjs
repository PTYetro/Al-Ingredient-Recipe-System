const { app, BrowserWindow, Tray, Menu, ipcMain, nativeImage } = require("electron");
const { execFileSync, spawn } = require("child_process");
const http = require("http");
const path = require("path");
const fs = require("fs");

const isDev = process.argv.includes("--dev");
const BACKEND_PORT = 5010;
const BACKEND_ORIGIN = `http://127.0.0.1:${BACKEND_PORT}`;
const BACKEND_HEALTH_URL = `${BACKEND_ORIGIN}/api/health`;

const TEXT = {
  appName: "\u667a\u80fd\u98df\u6750\u83dc\u8c31\u7cfb\u7edf",
  showWindow: "\u663e\u793a\u7a97\u53e3",
  quit: "\u9000\u51fa",
  starting: "\u6b63\u5728\u542f\u52a8\u670d\u52a1\uff0c\u8bf7\u7a0d\u7b49\u2026\u2026",
  loading: "\u6a21\u578b\u4e0e\u6570\u636e\u5e93\u52a0\u8f7d\u4e2d\uff0c\u8bf7\u7a0d\u7b49\u2026\u2026",
  ready: "\u670d\u52a1\u5df2\u542f\u52a8",
  missingBackend: "\u540e\u7aef\u670d\u52a1\u542f\u52a8\u5931\u8d25\uff0c\u8bf7\u786e\u8ba4\u5df2\u643a\u5e26 backend.exe\uff0c\u6216\u5df2\u5b89\u88c5 Python \u5e76\u643a\u5e26 backend \u76ee\u5f55\u3002",
  exited: "\u540e\u7aef\u670d\u52a1\u5df2\u9000\u51fa\uff0c\u8bf7\u68c0\u67e5 Python \u73af\u5883\u6216\u4f9d\u8d56\u3002",
  timeout: "\u540e\u7aef\u670d\u52a1\u542f\u52a8\u8d85\u65f6\uff0c\u8bf7\u68c0\u67e5 5010 \u7aef\u53e3\u6216\u4f9d\u8d56\u73af\u5883\u3002",
};

let mainWindow = null;
let tray = null;
let backendProcess = null;
let backendStartedByElectron = false;
let isStoppingBackend = false;
let isQuitting = false;
let backendStatus = {
  state: "starting",
  message: TEXT.starting,
};

function createTrayIcon() {
  const iconPath = getIconPath();
  if (fs.existsSync(iconPath)) {
    return nativeImage.createFromPath(iconPath);
  }

  const svg = `
    <svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">
      <defs>
        <linearGradient id="g" x1="0" x2="1" y1="0" y2="1">
          <stop offset="0" stop-color="#78d964"/>
          <stop offset="1" stop-color="#2f9b6b"/>
        </linearGradient>
      </defs>
      <circle cx="32" cy="32" r="30" fill="url(#g)"/>
      <text x="32" y="38" text-anchor="middle" font-family="Arial, sans-serif" font-size="20" font-weight="700" fill="#fff">YR</text>
    </svg>`;
  return nativeImage.createFromDataURL(`data:image/svg+xml;charset=utf-8,${encodeURIComponent(svg)}`);
}

function ensureTray() {
  if (tray) return tray;
  tray = new Tray(createTrayIcon());
  tray.setToolTip(TEXT.appName);
  tray.setContextMenu(Menu.buildFromTemplate([
    { label: TEXT.showWindow, click: showMainWindow },
    { type: "separator" },
    { label: TEXT.quit, click: quitApp },
  ]));
  tray.on("click", showMainWindow);
  return tray;
}

function showMainWindow() {
  if (!mainWindow) return;
  mainWindow.show();
  mainWindow.focus();
}

function sendWindowState() {
  if (!mainWindow) return;
  mainWindow.webContents.send("window:maximized-changed", mainWindow.isMaximized());
}

function sendBackendStatus(nextStatus) {
  backendStatus = { ...backendStatus, ...nextStatus };
  if (mainWindow && !mainWindow.isDestroyed()) {
    mainWindow.webContents.send("backend:status", backendStatus);
  }
}

function getProjectRoot() {
  if (app.isPackaged) return process.resourcesPath;
  return path.resolve(__dirname, "..", "..");
}

function getBackendPath() {
  return path.join(getProjectRoot(), "backend", "app.py");
}

function getBackendExePath() {
  return path.join(getProjectRoot(), "backend", "backend.exe");
}

function getIconPath() {
  if (app.isPackaged) return path.join(process.resourcesPath, "logo.ico");
  return path.resolve(__dirname, "..", "..", "logo.ico");
}

function healthCheck(timeoutMs = 1200) {
  return new Promise((resolve) => {
    const req = http.get(BACKEND_HEALTH_URL, { timeout: timeoutMs }, (res) => {
      res.resume();
      resolve(res.statusCode === 200);
    });
    req.on("timeout", () => {
      req.destroy();
      resolve(false);
    });
    req.on("error", () => resolve(false));
  });
}

function findPythonCommand() {
  const root = getProjectRoot();
  const candidates = [
    process.env.BACKEND_PYTHON ? [process.env.BACKEND_PYTHON] : null,
    [path.join(root, ".venv", "Scripts", "python.exe")],
    [path.join(root, "python", "python.exe")],
    ["python"],
    ["py", "-3"],
  ].filter(Boolean);

  return candidates.find(([cmd]) => fs.existsSync(cmd) || !path.isAbsolute(cmd));
}

async function waitForBackend(maxAttempts = 40) {
  for (let attempt = 1; attempt <= maxAttempts; attempt += 1) {
    if (await healthCheck()) {
      sendBackendStatus({ state: "ready", message: TEXT.ready });
      return true;
    }
    sendBackendStatus({
      state: "starting",
      message: attempt < 8 ? TEXT.starting : TEXT.loading,
    });
    await new Promise((resolve) => setTimeout(resolve, 700));
  }
  return false;
}

async function startBackend() {
  sendBackendStatus({ state: "starting", message: TEXT.starting });
  if (await healthCheck()) {
    sendBackendStatus({ state: "ready", message: TEXT.ready });
    return;
  }

  const backendApp = getBackendPath();
  const backendExe = getBackendExePath();
  const python = findPythonCommand();
  if (!fs.existsSync(backendExe) && (!fs.existsSync(backendApp) || !python)) {
    sendBackendStatus({ state: "error", message: TEXT.missingBackend });
    return;
  }

  const [command, ...args] = fs.existsSync(backendExe) ? [backendExe] : [...python, backendApp];
  backendStartedByElectron = true;
  isStoppingBackend = false;
  backendProcess = spawn(command, args, {
    cwd: getProjectRoot(),
    env: { ...process.env, HOST: "127.0.0.1", PORT: String(BACKEND_PORT) },
    windowsHide: true,
    stdio: "ignore",
  });

  backendProcess.on("exit", () => {
    backendProcess = null;
    if (!isStoppingBackend && backendStatus.state !== "ready") {
      sendBackendStatus({ state: "error", message: TEXT.exited });
    }
  });

  if (!(await waitForBackend())) {
    sendBackendStatus({ state: "error", message: TEXT.timeout });
  }
}

function runQuiet(command, args) {
  try {
    execFileSync(command, args, { windowsHide: true, stdio: "ignore" });
  } catch {
    // Cleanup is best effort.
  }
}

function sleepSync(ms) {
  runQuiet("powershell", ["-NoProfile", "-Command", `Start-Sleep -Milliseconds ${ms}`]);
}

function findPortOwners(port) {
  try {
    const output = execFileSync("netstat", ["-ano", "-p", "tcp"], {
      encoding: "utf8",
      windowsHide: true,
    });
    const pids = new Set();
    for (const line of output.split(/\r?\n/)) {
      if (!line.includes("LISTENING")) continue;
      const parts = line.trim().split(/\s+/);
      const localAddress = parts[1] || "";
      const pid = parts[4];
      if (localAddress.endsWith(`:${port}`) && /^\d+$/.test(pid)) {
        pids.add(pid);
      }
    }
    return [...pids];
  } catch {
    return [];
  }
}

function killProcessTree(pid) {
  if (pid) runQuiet("taskkill", ["/PID", String(pid), "/T", "/F"]);
}

function killBackendPortOwners() {
  for (const pid of findPortOwners(BACKEND_PORT)) {
    killProcessTree(pid);
  }
}

function stopBackend() {
  if (!backendStartedByElectron) return;
  isStoppingBackend = true;

  if (backendProcess) {
    backendProcess.removeAllListeners("exit");
    killProcessTree(backendProcess.pid);
    backendProcess = null;
  }

  killBackendPortOwners();
  sleepSync(800);
  killBackendPortOwners();
}

function quitApp() {
  if (isQuitting) return;
  isQuitting = true;
  stopBackend();
  if (mainWindow && !mainWindow.isDestroyed()) mainWindow.close();
  app.quit();
}

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1280,
    height: 820,
    minWidth: 1040,
    minHeight: 680,
    frame: false,
    titleBarStyle: "hidden",
    icon: getIconPath(),
    backgroundColor: "#f5f7fa",
    show: false,
    webPreferences: {
      preload: path.join(__dirname, "preload.cjs"),
      contextIsolation: true,
      nodeIntegration: false,
    },
  });

  mainWindow.once("ready-to-show", () => {
    mainWindow.show();
    sendWindowState();
  });

  mainWindow.on("close", (event) => {
    if (!isQuitting) {
      event.preventDefault();
      quitApp();
    }
  });
  mainWindow.on("maximize", sendWindowState);
  mainWindow.on("unmaximize", sendWindowState);
  mainWindow.on("restore", sendWindowState);

  if (isDev) {
    mainWindow.loadURL("http://127.0.0.1:5173");
  } else {
    mainWindow.loadFile(path.join(__dirname, "..", "dist", "index.html"));
  }
}

app.whenReady().then(() => {
  createWindow();
  ensureTray();
  startBackend();

  app.on("activate", () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
    showMainWindow();
  });
});

app.on("window-all-closed", (event) => {
  if (!isQuitting) event.preventDefault();
});

ipcMain.handle("window:close", () => {
  quitApp();
});

ipcMain.handle("window:minimize-to-tray", () => {
  ensureTray();
  if (mainWindow) mainWindow.hide();
});

ipcMain.handle("window:toggle-maximize", () => {
  if (!mainWindow) return false;
  if (mainWindow.isMaximized()) {
    mainWindow.unmaximize();
  } else {
    mainWindow.maximize();
  }
  sendWindowState();
  return mainWindow.isMaximized();
});

ipcMain.handle("window:is-maximized", () => {
  return mainWindow ? mainWindow.isMaximized() : false;
});

ipcMain.handle("backend:status", () => backendStatus);

app.on("before-quit", () => {
  isQuitting = true;
  stopBackend();
});
