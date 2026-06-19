import React from "react";
import "./VideoFeed.css";

const JOINT_ROWS = [
  { key: "shoulder_hip", label: "Shoulder / Hip" },
  { key: "hip_knee",     label: "Hip / Knee" },
  { key: "knee_ankle",   label: "Knee / Ankle" },
];

export default function VideoFeed({ frameB64, contactPoseB64, jointAngles }) {
  return (
    <section className="video-section">
      <div className="video-wrapper">
        {frameB64 ? (
          <img
            className="video-frame"
            src={`data:image/jpeg;base64,${frameB64}`}
            alt="Live feed"
            draggable={false}
          />
        ) : (
          <div className="video-placeholder">Waiting for camera feed…</div>
        )}

        {/* Contact pose overlay — bottom-left corner */}
        <div className="contact-overlay">
          <div className="contact-overlay-label">Pose at Contact</div>
          {contactPoseB64 ? (
            <img
              className="contact-overlay-img"
              src={`data:image/jpeg;base64,${contactPoseB64}`}
              alt="Pose at contact"
              draggable={false}
            />
          ) : (
            <div className="contact-overlay-placeholder">Awaiting kick…</div>
          )}
        </div>
      </div>

      {/* Joint angles — bottom bar */}
      <div className="video-bottom-row">
        <div className="joint-table-card">
          <div className="card-label">Joint Angles</div>
          <table className="joint-table">
            <thead>
              <tr>
                <th>Joint</th>
                <th>Left</th>
                <th>Right</th>
              </tr>
            </thead>
            <tbody>
              {JOINT_ROWS.map(({ key, label }) => {
                const left  = jointAngles?.[key]?.left  ?? "—";
                const right = jointAngles?.[key]?.right ?? "—";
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
      </div>
    </section>
  );
}
