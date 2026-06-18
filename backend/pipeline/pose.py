import numpy as np

# MediaPipe is imported lazily so the system works without it
try:
    import mediapipe as mp
    _MP_AVAILABLE = True
except ImportError:
    _MP_AVAILABLE = False

# COCO keypoint order (YOLOv11 Pose uses COCO 17-point skeleton)
COCO_KEYPOINTS = [
    "nose", "left_eye", "right_eye", "left_ear", "right_ear",
    "left_shoulder", "right_shoulder", "left_elbow", "right_elbow",
    "left_wrist", "right_wrist", "left_hip", "right_hip",
    "left_knee", "right_knee", "left_ankle", "right_ankle",
]

COCO_SKELETON = [
    (5, 6), (5, 7), (7, 9), (6, 8), (8, 10),
    (5, 11), (6, 12), (11, 12), (11, 13), (13, 15),
    (12, 14), (14, 16),
]

KP = {name: i for i, name in enumerate(COCO_KEYPOINTS)}


class PoseEstimator:
    def __init__(self, min_detection_confidence=0.5, min_tracking_confidence=0.5):
        self._mp_pose = None
        if _MP_AVAILABLE:
            self._mp_pose = mp.solutions.pose.Pose(
                static_image_mode=False,
                min_detection_confidence=min_detection_confidence,
                min_tracking_confidence=min_tracking_confidence,
            )

    def mediapipe_fallback(self, frame, bbox=None):
        """Run MediaPipe Pose on an (optionally cropped) frame region."""
        if not _MP_AVAILABLE or self._mp_pose is None:
            return None
        import cv2
        h, w = frame.shape[:2]
        if bbox is not None:
            x1, y1, x2, y2 = bbox
            x1, y1 = max(0, x1), max(0, y1)
            x2, y2 = min(w, x2), min(h, y2)
            roi = frame[y1:y2, x1:x2]
            offset = (x1, y1)
        else:
            roi = frame
            offset = (0, 0)

        rgb = cv2.cvtColor(roi, cv2.COLOR_BGR2RGB)
        result = self._mp_pose.process(rgb)
        if not result.pose_landmarks:
            return None

        rh, rw = roi.shape[:2]
        keypoints = []
        for lm in result.pose_landmarks.landmark:
            px = int(lm.x * rw) + offset[0]
            py = int(lm.y * rh) + offset[1]
            keypoints.append([px, py])

        # MediaPipe returns 33 points; map subset to COCO 17
        MP_TO_COCO = {
            0: 0,   # nose
            2: 1,   # left_eye
            5: 2,   # right_eye
            7: 3,   # left_ear
            8: 4,   # right_ear
            11: 5,  # left_shoulder
            12: 6,  # right_shoulder
            13: 7,  # left_elbow
            14: 8,  # right_elbow
            15: 9,  # left_wrist
            16: 10, # right_wrist
            23: 11, # left_hip
            24: 12, # right_hip
            25: 13, # left_knee
            26: 14, # right_knee
            27: 15, # left_ankle
            28: 16, # right_ankle
        }
        coco_kps = [[0, 0]] * 17
        for mp_idx, coco_idx in MP_TO_COCO.items():
            if mp_idx < len(keypoints):
                coco_kps[coco_idx] = keypoints[mp_idx]
        return coco_kps

    def compute_joint_angles(self, keypoints):
        """Return joint angles (degrees) for the standard biomechanical joints."""
        kps = np.array(keypoints)

        def angle(a, b, c):
            """Signed angle at vertex b."""
            v1 = np.array(a) - np.array(b)
            v2 = np.array(c) - np.array(b)
            cos_a = np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2) + 1e-6)
            return float(np.degrees(np.arccos(np.clip(cos_a, -1, 1))))

        def _pt(name):
            return kps[KP[name]].tolist()

        try:
            return {
                "shoulder_hip": {
                    "left": round(angle(_pt("left_shoulder"), _pt("left_hip"), _pt("left_knee")), 1),
                    "right": round(angle(_pt("right_shoulder"), _pt("right_hip"), _pt("right_knee")), 1),
                },
                "hip_knee": {
                    "left": round(angle(_pt("left_hip"), _pt("left_knee"), _pt("left_ankle")), 1),
                    "right": round(angle(_pt("right_hip"), _pt("right_knee"), _pt("right_ankle")), 1),
                },
                "knee_ankle": {
                    "left": round(angle(_pt("left_knee"), _pt("left_ankle"), _pt("left_wrist")), 1),
                    "right": round(angle(_pt("right_knee"), _pt("right_ankle"), _pt("right_wrist")), 1),
                },
            }
        except Exception:
            return None

    def close(self):
        if self._mp_pose:
            self._mp_pose.close()
