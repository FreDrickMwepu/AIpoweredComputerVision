import React from "react";
import "./PoseContactView.css";

export default function PoseContactView({ imageB64 }) {
  return (
    <div className="contact-view">
      <div className="card-label">CONTACT POSE</div>
      {imageB64 ? (
        <img
          className="contact-img"
          src={`data:image/jpeg;base64,${imageB64}`}
          alt="Pose at contact"
          draggable={false}
        />
      ) : (
        <div className="contact-placeholder">—</div>
      )}
    </div>
  );
}
