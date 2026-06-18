import cv2
import numpy as np
from pipeline.pose import COCO_SKELETON, COCO_KEYPOINTS

ORANGE = (0, 140, 255)
GREEN = (0, 255, 0)
RED = (0, 0, 255)
WHITE = (255, 255, 255)
CYAN = (255, 255, 0)
DARK = (30, 30, 30)


def draw_skeleton(frame, keypoints, conf=None, threshold=0.3,
                  joint_color=ORANGE, bone_color=WHITE, radius=4):
    kps = np.array(keypoints)
    for i, j in COCO_SKELETON:
        if i >= len(kps) or j >= len(kps):
            continue
        pi, pj = kps[i], kps[j]
        ci = conf[i] if conf else 1.0
        cj = conf[j] if conf else 1.0
        if ci < threshold or cj < threshold:
            continue
        if all(pi == 0) or all(pj == 0):
            continue
        cv2.line(frame, tuple(pi.astype(int)), tuple(pj.astype(int)), bone_color, 2)
    for idx, pt in enumerate(kps):
        c = conf[idx] if conf else 1.0
        if c < threshold or all(pt == 0):
            continue
        cv2.circle(frame, tuple(pt.astype(int)), radius, joint_color, -1)


def draw_player_id(frame, player_id, bbox):
    x1, y1, x2, y2 = bbox
    cx = (x1 + x2) // 2
    label = f"Player #{player_id}"
    cv2.putText(frame, label, (cx - 30, y1 - 25),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, WHITE, 2)
    # Red downward arrow
    cv2.arrowedLine(frame, (cx, y1 - 15), (cx, y1 - 5), RED, 2, tipLength=0.5)


def draw_ball(frame, center, trajectory=None, radius=10):
    if center is None:
        return
    cv2.circle(frame, tuple(center), radius, ORANGE, 2)
    cv2.circle(frame, tuple(center), 3, WHITE, -1)
    if trajectory and len(trajectory) > 1:
        pts = np.array(trajectory[-20:], dtype=np.int32)
        for i in range(1, len(pts)):
            alpha = i / len(pts)
            color = tuple(int(c * alpha) for c in ORANGE)
            cv2.line(frame, tuple(pts[i - 1]), tuple(pts[i]), color, 2)


def draw_ball_coords(frame, center):
    if center is None:
        return
    label = f"({center[0]}, {center[1]})"
    cv2.putText(frame, label, (center[0] + 12, center[1] - 8),
                cv2.FONT_HERSHEY_SIMPLEX, 0.45, CYAN, 1)


def draw_frame_info(frame, frame_number, total_frames):
    h, w = frame.shape[:2]
    label = f"Frame {frame_number}"
    if total_frames > 0:
        label += f" / {total_frames}"
    cv2.putText(frame, label, (10, h - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, WHITE, 1)


def capture_contact_pose(frame, keypoints, bbox, size=(160, 160)):
    """Crop and return a small pose snapshot (contact frame)."""
    if bbox is None:
        return None
    x1, y1, x2, y2 = [int(v) for v in bbox]
    pad = 20
    h, w = frame.shape[:2]
    x1, y1 = max(0, x1 - pad), max(0, y1 - pad)
    x2, y2 = min(w, x2 + pad), min(h, y2 + pad)
    roi = frame[y1:y2, x1:x2].copy()
    if roi.size == 0:
        return None
    roi_small = cv2.resize(roi, size)
    # Re-draw skeleton on the cropped ROI
    if keypoints is not None:
        shifted = [(max(0, int(pt[0]) - x1), max(0, int(pt[1]) - y1)) for pt in keypoints]
        sx = size[0] / max(x2 - x1, 1)
        sy = size[1] / max(y2 - y1, 1)
        scaled = [[int(p[0] * sx), int(p[1] * sy)] for p in shifted]
        draw_skeleton(roi_small, scaled, joint_color=ORANGE, bone_color=WHITE, radius=3)
    return roi_small
