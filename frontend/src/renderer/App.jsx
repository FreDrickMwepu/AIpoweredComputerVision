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
  const [analytics, setAnalytics] = useState(DEFAULT_ANALYTICS);
  const [connected, setConnected] = useState(false);
  const wsRef = useRef(null);
  const reconnectTimer = useRef(null);

  // Direct DOM refs — frame and contact pose bypass React state entirely
  const videoImgRef = useRef(null);
  const contactImgRef = useRef(null);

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

        // Write video frame directly to <img> — no React re-render
        if (data.frame && videoImgRef.current) {
          videoImgRef.current.src = `data:image/jpeg;base64,${data.frame}`;
        }

        // Contact pose — same direct DOM write
        if (data.contact_pose && contactImgRef.current) {
          contactImgRef.current.src = `data:image/jpeg;base64,${data.contact_pose}`;
          contactImgRef.current.style.display = "block";
          if (contactImgRef.current.parentElement) {
            const placeholder = contactImgRef.current.parentElement.querySelector(".contact-overlay-placeholder");
            if (placeholder) placeholder.style.display = "none";
          }
        }

        // Analytics only triggers React re-render (happens every INFER_EVERY frames)
        if (data.analytics) setAnalytics(data.analytics);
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
          videoImgRef={videoImgRef}
          contactImgRef={contactImgRef}
          jointAngles={analytics.joint_angles}
        />
        <AnalyticsPanel analytics={analytics} />
      </main>
    </div>
  );
}
