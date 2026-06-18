import React from "react";
import PoseContactView from "./PoseContactView";
import JointAngleTable from "./JointAngleTable";
import "./VideoFeed.css";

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
          <div className="video-placeholder">
            <span>Waiting for camera feed…</span>
          </div>
        )}
      </div>
      <div className="video-bottom-row">
        <PoseContactView imageB64={contactPoseB64} />
        <JointAngleTable angles={jointAngles} />
      </div>
    </section>
  );
}
