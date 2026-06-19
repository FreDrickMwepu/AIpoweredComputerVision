const { contextBridge, ipcRenderer } = require("electron");

contextBridge.exposeInMainWorld("platform", {
  name: process.platform,
});

contextBridge.exposeInMainWorld("electronAPI", {
  quit: () => ipcRenderer.send("app:quit"),
});
