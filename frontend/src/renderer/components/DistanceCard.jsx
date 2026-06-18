import React from "react";
import "./DistanceCard.css";

export default function DistanceCard({ distance, coords3d }) {
  return (
    <div className="analytics-card distance-card">
      <div className="card-label">DISTANCE TO GOAL</div>
      <div className="distance-value">
        {distance != null ? distance.toFixed(1) : "—"}
        <span className="unit"> M</span>
      </div>
      <div className="card-divider" />
      <div className="card-label">3D COORDINATES</div>
      {coords3d ? (
        <>
          <div className="card-row">
            <span className="axis">X</span>
            <span className="sub-value">{coords3d.x} m</span>
          </div>
          <div className="card-row">
            <span className="axis">Y</span>
            <span className="sub-value">{coords3d.y} m</span>
          </div>
          <div className="card-row">
            <span className="axis">Z</span>
            <span className="sub-value">{coords3d.z} m</span>
          </div>
        </>
      ) : (
        <div className="sub-value">—</div>
      )}
    </div>
  );
}
