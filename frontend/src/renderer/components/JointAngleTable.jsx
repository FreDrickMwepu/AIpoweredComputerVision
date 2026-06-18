import React from "react";
import "./JointAngleTable.css";

const ROWS = [
  { key: "shoulder_hip", label: "Shoulder → Hip" },
  { key: "hip_knee",     label: "Hip → Knee" },
  { key: "knee_ankle",   label: "Knee → Ankle" },
];

export default function JointAngleTable({ angles }) {
  return (
    <div className="joint-table-card">
      <div className="card-label">JOINT ANGLES</div>
      <table className="joint-table">
        <thead>
          <tr>
            <th>Joint</th>
            <th>Left</th>
            <th>Right</th>
          </tr>
        </thead>
        <tbody>
          {ROWS.map(({ key, label }) => {
            const left  = angles?.[key]?.left  ?? "—";
            const right = angles?.[key]?.right ?? "—";
            return (
              <tr key={key}>
                <td>{label}</td>
                <td>{typeof left  === "number" ? `${left}°`  : left}</td>
                <td>{typeof right === "number" ? `${right}°` : right}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
