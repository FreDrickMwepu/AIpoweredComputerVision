import React from "react";
import "./SpeedCard.css";

export default function SpeedCard({ speed, peakSpeed, ballPixel }) {
  return (
    <div className="analytics-card speed-card">
      <div className="card-label">SHOT SPEED</div>
      <div className="speed-value">{speed ?? 0}<span className="unit"> KM/H</span></div>
      <div className="card-row">
        <span className="sub-label">Current</span>
        <span className="sub-value">{speed ?? 0} km/h</span>
      </div>
      <div className="card-row">
        <span className="sub-label">Peak</span>
        <span className="sub-value">{peakSpeed ?? 0} km/h</span>
      </div>
      <div className="card-divider" />
      <div className="card-label">BALL PIXEL</div>
      <div className="card-row">
        <span className="sub-label">X</span>
        <span className="sub-value">{ballPixel?.[0] ?? "—"}</span>
      </div>
      <div className="card-row">
        <span className="sub-label">Y</span>
        <span className="sub-value">{ballPixel?.[1] ?? "—"}</span>
      </div>
    </div>
  );
}
