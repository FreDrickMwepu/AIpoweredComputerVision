import numpy as np
from ultralytics import YOLO
import os


class Detector:
    """YOLOv11 player + ball detection with integrated ByteTrack tracking."""

    # COCO class IDs
    PERSON_CLASS = 0
    SPORTS_BALL_CLASS = 32

    def __init__(self, model_path="yolo11n.pt", pose_model_path="yolo11n-pose.pt",
                 conf=0.4, device="cpu"):
        self.conf = conf
        self.device = device
        self.det_model = YOLO(model_path)
        self.pose_model = YOLO(pose_model_path)

    def detect(self, frame):
        """Run detection on a single frame. Returns (players, ball, raw_results)."""
        results = self.det_model.track(
            frame,
            persist=True,
            conf=self.conf,
            device=self.device,
            classes=[self.PERSON_CLASS, self.SPORTS_BALL_CLASS],
            tracker="bytetrack.yaml",
            verbose=False,
        )
        players = []
        ball = None
        if results and results[0].boxes is not None:
            boxes = results[0].boxes
            for box in boxes:
                cls = int(box.cls[0])
                conf = float(box.conf[0])
                xyxy = box.xyxy[0].cpu().numpy().astype(int)
                track_id = int(box.id[0]) if box.id is not None else -1
                entry = {"bbox": xyxy.tolist(), "conf": conf, "id": track_id}
                if cls == self.PERSON_CLASS:
                    players.append(entry)
                elif cls == self.SPORTS_BALL_CLASS:
                    cx = int((xyxy[0] + xyxy[2]) / 2)
                    cy = int((xyxy[1] + xyxy[3]) / 2)
                    entry["center"] = [cx, cy]
                    ball = entry
        return players, ball, results[0]

    def detect_pose(self, frame):
        """Run YOLO Pose on a single frame. Returns keypoints per person."""
        results = self.pose_model(
            frame,
            conf=self.conf,
            device=self.device,
            verbose=False,
        )
        poses = []
        if results and results[0].keypoints is not None:
            kps = results[0].keypoints.xy.cpu().numpy()      # (N, 17, 2)
            confs = results[0].keypoints.conf.cpu().numpy()  # (N, 17)
            for person_kps, person_confs in zip(kps, confs):
                poses.append({
                    "keypoints": person_kps.tolist(),
                    "conf": person_confs.tolist(),
                })
        return poses
