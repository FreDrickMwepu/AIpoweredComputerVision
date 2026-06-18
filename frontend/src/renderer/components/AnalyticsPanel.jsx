import React from "react";
import SpeedCard from "./SpeedCard";
import DistanceCard from "./DistanceCard";
import GoalPredictionCard from "./GoalPredictionCard";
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

  return (
    <aside className="analytics-panel">
      <SpeedCard
        speed={shot_speed_kmh}
        peakSpeed={peak_speed_kmh}
        ballPixel={ball_pixel}
      />
      <DistanceCard
        distance={distance_to_goal_m}
        coords3d={ball_3d}
      />
      <GoalPredictionCard
        prediction={goal_prediction}
        goalLineActive={goal_line_active}
      />
      <div className="frame-card">
        <div className="card-label">FRAME</div>
        <div className="frame-value">
          {frame_number}
          {total_frames > 0 && (
            <span className="frame-total"> / {total_frames}</span>
          )}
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
