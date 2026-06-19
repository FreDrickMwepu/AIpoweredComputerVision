import React, { useEffect, useRef, useState, useCallback } from "react";
import VideoFeed from "./components/VideoFeed";
import AnalyticsPanel from "./components/AnalyticsPanel";
import "./styles/app.css";

const WS_URL = "ws://localhost:8765";
const RECONNECT_DELAY_MS = 2000;

const DEFAULT_ANALYTICS = {
  frame_number: 0,
  total_frames: 0,
  shot_speed_kmh: 0,
  peak_speed_kmh: 0,
  ball_pixel: null,
  distance_to_goal_m: 0,
  ball_3d: null,
  goal_prediction: "NO GOAL",
  goal_line_active: false,
  joint_angles: null,
  players: [],
};

export default function App() {
  const [frameB64, setFrameB64] = useState(null);
  const [contactPoseB64, setContactPoseB64] = useState(null);
  const [analytics, setAnalytics] = useState(DEFAULT_ANALYTICS);
  const [connected, setConnected] = useState(false);
  const wsRef = useRef(null);
  const reconnectTimer = useRef(null);

  const connect = useCallback(() => {
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) return;

    const ws = new WebSocket(WS_URL);
    wsRef.current = ws;

    ws.onopen = () => {
      setConnected(true);
      clearTimeout(reconnectTimer.current);
    };

    ws.onmessage = (evt) => {
      try {
        const data = JSON.parse(evt.data);
        if (data.frame) setFrameB64(data.frame);
        if (data.analytics) setAnalytics(data.analytics);
        if (data.contact_pose) setContactPoseB64(data.contact_pose);
      } catch {
        // malformed message — ignore
      }
    };

    ws.onclose = () => {
      setConnected(false);
      reconnectTimer.current = setTimeout(connect, RECONNECT_DELAY_MS);
    };

    ws.onerror = () => ws.close();
  }, []);

  useEffect(() => {
    connect();
    return () => {
      clearTimeout(reconnectTimer.current);
      wsRef.current?.close();
    };
  }, [connect]);

  const handleKill = useCallback(() => {
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ command: "shutdown" }));
    }
    clearTimeout(reconnectTimer.current);
    wsRef.current?.close();
    setTimeout(() => window.electronAPI?.quit(), 300);
  }, []);

  return (
    <div className="app-root">
      <header className="app-header">
        <span className="app-title">CV Sports Analytics</span>
        <span className={`status-dot ${connected ? "online" : "offline"}`} />
        <span className="status-label">{connected ? "LIVE" : "CONNECTING…"}</span>
        <button className="kill-btn" onClick={handleKill} title="Stop & close">
          <svg width="12" height="12" viewBox="0 0 12 12" fill="none">
            <line x1="1" y1="1" x2="11" y2="11" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/>
            <line x1="11" y1="1" x2="1" y2="11" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/>
          </svg>
          KILL
        </button>
      </header>
      <main className="app-body">
        <VideoFeed
          frameB64={frameB64}
          contactPoseB64={contactPoseB64}
          jointAngles={analytics.joint_angles}
        />
        <AnalyticsPanel analytics={analytics} />
      </main>
    </div>
  );
}
