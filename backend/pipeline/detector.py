import cv2
import numpy as np
from PIL import Image
from rfdetr import RFDETRLarge
import supervision as sv
from ultralytics import YOLO


class Detector:
    """RF-DETR player + ball detection with ByteTrack tracking, YOLO Pose for keypoints."""

    PERSON_CLASS = 0
    SPORTS_BALL_CLASS = 32

    def __init__(self, pose_model_path="yolo11n-pose.pt", conf=0.4, device="cpu"):
        self.conf = conf
        self.device = device
        self.det_model = RFDETRLarge(device=device)
        self.tracker = sv.ByteTrack()
        self.pose_model = YOLO(pose_model_path)

    def detect(self, frame):
        """Run RF-DETR detection on a single frame. Returns (players, ball, detections)."""
        pil_image = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        detections = self.det_model.predict(pil_image, threshold=self.conf)

        # Keep only persons and sports balls
        mask = np.isin(detections.class_id, [self.PERSON_CLASS, self.SPORTS_BALL_CLASS])
        detections = detections[mask]

        detections = self.tracker.update_with_detections(detections)

        players = []
        ball = None

        for i in range(len(detections)):
            cls = int(detections.class_id[i])
            conf = float(detections.confidence[i])
            xyxy = detections.xyxy[i].astype(int).tolist()
            track_id = int(detections.tracker_id[i]) if detections.tracker_id is not None else -1

            entry = {"bbox": xyxy, "conf": conf, "id": track_id}
            if cls == self.PERSON_CLASS:
                players.append(entry)
            elif cls == self.SPORTS_BALL_CLASS:
                cx = int((xyxy[0] + xyxy[2]) / 2)
                cy = int((xyxy[1] + xyxy[3]) / 2)
                entry["center"] = [cx, cy]
                ball = entry

        return players, ball, detections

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
            kps = results[0].keypoints.xy.cpu().numpy()
            confs = results[0].keypoints.conf.cpu().numpy()
            for person_kps, person_confs in zip(kps, confs):
                poses.append({
                    "keypoints": person_kps.tolist(),
                    "conf": person_confs.tolist(),
                })
        return poses
