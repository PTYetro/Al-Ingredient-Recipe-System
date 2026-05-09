const { contextBridge, ipcRenderer } = require("electron");

contextBridge.exposeInMainWorld("electronWindow", {
  close: () => ipcRenderer.invoke("window:close"),
  minimizeToTray: () => ipcRenderer.invoke("window:minimize-to-tray"),
  toggleMaximize: () => ipcRenderer.invoke("window:toggle-maximize"),
  isMaximized: () => ipcRenderer.invoke("window:is-maximized"),
  getBackendStatus: () => ipcRenderer.invoke("backend:status"),
  onBackendStatus: (callback) => {
    const listener = (_event, value) => callback(value);
    ipcRenderer.on("backend:status", listener);
    return () => ipcRenderer.removeListener("backend:status", listener);
  },
  onMaximizedChanged: (callback) => {
    const listener = (_event, value) => callback(value);
    ipcRenderer.on("window:maximized-changed", listener);
    return () => ipcRenderer.removeListener("window:maximized-changed", listener);
  },
});
