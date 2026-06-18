// Preload is intentionally minimal — the renderer connects to the
// WebSocket directly using the browser WebSocket API.
const { contextBridge } = require("electron");

contextBridge.exposeInMainWorld("platform", {
  name: process.platform,
});
