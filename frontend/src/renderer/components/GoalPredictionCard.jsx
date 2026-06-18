import React from "react";
import "./GoalPredictionCard.css";

export default function GoalPredictionCard({ prediction, goalLineActive }) {
  const isGoal = prediction === "GOAL";
  return (
    <div className="analytics-card goal-card">
      <div className="card-label">GOAL PREDICTION</div>
      <div className={`prediction-badge ${isGoal ? "goal-yes" : "goal-no"}`}>
        {isGoal ? "GOAL" : "NO GOAL"}
      </div>
      <div className="card-divider" />
      <div className="card-label">GOAL LINE DETECTOR</div>
      <div className={`detector-status ${goalLineActive ? "active" : "inactive"}`}>
        {goalLineActive ? "ACTIVE" : "INACTIVE"}
      </div>
    </div>
  );
}
