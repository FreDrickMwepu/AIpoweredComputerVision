import React from "react";
import "./AnalyticsPanel.css";

export default function AnalyticsPanel({ analytics }) {
  const {
    shot_speed_kmh,
    peak_speed_kmh,
    ball_pixel,
    distance_to_goal_m,
    ball_3d,
    goal_prediction,
    goal_line_active,
    frame_number,
    total_frames,
  } = analytics;

  const isGoal = goal_prediction === "GOAL";

  return (
    <aside className="analytics-panel">

      {/* SHOT SPEED */}
      <div className="analytics-section">
        <div className="section-label">Shot Speed</div>
        <div className="section-value">
          {shot_speed_kmh ?? 0}<span className="unit">KM/H</span>
        </div>
        <div className="section-meta">
          CURRENT SPEED: <span>{shot_speed_kmh ?? 0} KM/H</span>
          &nbsp;&nbsp;PEAK: <span>{peak_speed_kmh ?? 0} KM/H</span>
          <br />
          BALL PX:&nbsp;
          <span>
            {ball_pixel ? `${ball_pixel[0]}  ${ball_pixel[1]}` : "— —"}
          </span>
        </div>
      </div>

      {/* BALL DISTANCE TO GOAL LINE */}
      <div className="analytics-section">
        <div className="section-label">Ball Distance to Goal Line</div>
        <div className="section-value">
          {distance_to_goal_m != null ? distance_to_goal_m.toFixed(1) : "—"}
          <span className="unit">M</span>
        </div>
        <div className="section-meta">
          {ball_3d ? (
            <>
              X: <span>{ball_3d.x}</span>
              &nbsp;&nbsp;Y: <span>{ball_3d.y}</span>
              &nbsp;&nbsp;Z: <span>{ball_3d.z}</span>
            </>
          ) : (
            "X: —  Y: —  Z: —"
          )}
        </div>
      </div>

      {/* GOAL */}
      <div className="analytics-section">
        <div className="section-label">Goal?</div>
        <div className={`goal-value ${isGoal ? "yes" : "no"}`}>
          {isGoal ? "GOAL" : "NO"}
        </div>
        <div className={`detector-row ${goal_line_active ? "active" : "inactive"}`}>
          CROSS DETECTOR: {goal_line_active ? "ACTIVE" : "INACTIVE"}
        </div>
      </div>

      {/* FRAME */}
      <div className="frame-section">
        <div className="frame-label">Frame</div>
        <div className="frame-value">
          {frame_number}
          {total_frames > 0 && ` / ${total_frames}`}
        </div>
        {total_frames > 0 && (
          <div className="progress-bar">
            <div
              className="progress-fill"
              style={{ width: `${(frame_number / total_frames) * 100}%` }}
            />
          </div>
        )}
      </div>

    </aside>
  );
}
