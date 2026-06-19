"""
Computer Vision Sports Analytics — Python backend
WebSocket server: ws://localhost:8765

Sends JSON messages to all connected clients:
  { "frame": "<base64 JPEG>", "analytics": { ... }, "contact_pose": "<base64 JPEG>" }

Usage:
  python main.py                        # default webcam (index 0)
  python main.py --source 1             # webcam index 1
  python main.py --source video.mp4     # video file

macOS camera permission:
  If the camera fails to open, go to:
  System Settings > Privacy & Security > Camera
  and enable access for Terminal (or your IDE).
"""

import argparse
import asyncio
import base64
import json
import logging
import sys
import cv2
import numpy as np
import websockets

from pipeline.camera import Camera
from pipeline.detector import Detector
from pipeline.pose import PoseEstimator, COCO_KEYPOINTS
from pipeline.ball_tracker import BallTracker
from pipeline.goal_detector import GoalDetector
from pipeline.analytics import Analytics
from pipeline.predictor import GoalPredictor
from utils.drawing import (
    draw_skeleton, draw_player_id, draw_ball,
    draw_ball_coords, draw_frame_info, capture_contact_pose,
)

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
log = logging.getLogger("backend")

HOST = "localhost"
PORT = 8765
FRAME_WIDTH = 1280
FRAME_HEIGHT = 720
JPEG_QUALITY = 60          # lower = faster, smaller payload
DISPLAY_WIDTH = 960        # downscale before sending to reduce WebSocket payload
CONF_THRESHOLD = 0.4
YOLO_POSE_MIN_CONF = 0.3   # below this, fall back to MediaPipe
CAMERA_RETRY_DELAY = 3.0   # seconds between camera open retries
INFER_EVERY = 3            # run heavy ML every N frames; Kalman fills the gaps

clients: set = set()
stop_event: asyncio.Event | None = None


def frame_to_b64(frame, quality=JPEG_QUALITY):
    _, buf = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, quality])
    return base64.b64encode(buf).decode("utf-8")


async def broadcast(message: str):
    if not clients:
        return
    await asyncio.gather(*[ws.send(message) for ws in clients], return_exceptions=True)


async def register(websocket):
    clients.add(websocket)
    log.info(f"Client connected — total: {len(clients)}")
    try:
        async for raw in websocket:
            try:
                data = json.loads(raw)
                if data.get("command") == "shutdown":
                    log.info("Shutdown command received — stopping pipeline")
                    if stop_event:
                        stop_event.set()
            except (json.JSONDecodeError, TypeError):
                pass
    finally:
        clients.discard(websocket)
        log.info(f"Client disconnected — total: {len(clients)}")


async def cv_pipeline(source, stop_event: asyncio.Event):
    cam = Camera(source, FRAME_WIDTH, FRAME_HEIGHT)

    # Retry opening the camera — on macOS the first open triggers a permission
    # dialog; subsequent opens succeed once the user grants access.
    attempt = 0
    while not cam.open():
        attempt += 1
        if attempt == 1:
            log.error(
                "Cannot open camera/video source '%s'. "
                "If this is a webcam on macOS, go to:\n"
                "  System Settings > Privacy & Security > Camera\n"
                "and grant access to Terminal (or your IDE), then restart.\n"
                "Retrying every %.0fs — press Ctrl+C to quit.",
                source, CAMERA_RETRY_DELAY,
            )
        await asyncio.sleep(CAMERA_RETRY_DELAY)
        if stop_event.is_set():
            return

    detector = Detector(conf=CONF_THRESHOLD, device="cpu")
    pose_est = PoseEstimator()
    ball_tracker = BallTracker(fps=cam.actual_fps)
    goal_det = GoalDetector(frame_width=FRAME_WIDTH, frame_height=FRAME_HEIGHT)
    ball_tracker.pixels_per_meter = goal_det.pixels_per_meter
    analytics = Analytics(fps=cam.actual_fps)
    predictor = GoalPredictor(goal_detector=goal_det)

    contact_pose_frame = None
    contact_locked = False

    # Cached inference results reused on non-inference frames
    cached_players = []
    cached_ball = None
    cached_primary_pose = None
    cached_primary_bbox = None
    cached_joint_angles = None
    infer_idx = 0

    is_live = isinstance(source, int)
    loop = asyncio.get_event_loop()

    # Warm-up: discard the first few frames — macOS cameras often return
    # stale/black frames immediately after opening.
    if is_live:
        log.info("Warming up camera (discarding first 10 frames)…")
        for _ in range(10):
            await loop.run_in_executor(None, cam.read)

    log.info("CV pipeline started")
    consecutive_failures = 0

    while not stop_event.is_set():
        ret, frame = await loop.run_in_executor(None, cam.read)
        if not ret:
            if is_live:
                # Transient camera hiccup — brief pause then retry.
                consecutive_failures += 1
                if consecutive_failures % 30 == 1:
                    log.warning("Camera read failed (attempt %d), retrying…", consecutive_failures)
                await asyncio.sleep(0.033)
                continue
            else:
                # Video file exhausted — loop back to start.
                log.info("Video source exhausted, looping")
                cam.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                cam.frame_count = 0
                predictor.reset()
                ball_tracker.reset()
                contact_locked = False
                continue
        consecutive_failures = 0
        infer_idx += 1
        run_infer = (infer_idx % INFER_EVERY == 0)

        # --- Detection (heavy — runs every INFER_EVERY frames) ---
        if run_infer:
            players, ball, _ = await loop.run_in_executor(None, detector.detect, frame)

            primary_bbox = players[0]["bbox"] if players else None

            yolo_poses = await loop.run_in_executor(None, detector.detect_pose, frame)
            primary_pose = None
            if yolo_poses:
                best_pose = yolo_poses[0]
                kps = best_pose["keypoints"]
                confs = best_pose["conf"]
                mean_conf = float(np.mean([c for c in confs if c > 0]))
                if mean_conf >= YOLO_POSE_MIN_CONF:
                    primary_pose = kps
                else:
                    primary_pose = await loop.run_in_executor(
                        None, pose_est.mediapipe_fallback, frame, primary_bbox
                    )
            elif primary_bbox is not None:
                primary_pose = await loop.run_in_executor(
                    None, pose_est.mediapipe_fallback, frame, primary_bbox
                )

            cached_players = players
            cached_ball = ball
            cached_primary_pose = primary_pose
            cached_primary_bbox = primary_bbox
            cached_joint_angles = pose_est.compute_joint_angles(primary_pose) if primary_pose else None
        else:
            players = cached_players
            ball = cached_ball
            primary_pose = cached_primary_pose
            primary_bbox = cached_primary_bbox

        # --- Ball tracking ---
        # Kalman update on inference frames; predict-only on skipped frames
        if run_infer and ball:
            ball_center = ball_tracker.update(ball["center"])
        else:
            ball_center = ball_tracker.predict()

        # --- Goal prediction ---
        goal_pred, confirmed = predictor.predict(ball_tracker, goal_det)

        # Capture contact pose whenever the ball is moving and a pose is visible.
        # Reset the lock when the ball slows to a stop so the next kick updates it.
        if ball_tracker.speed_kmh < 1.0:
            contact_locked = False
        if ball_tracker.speed_kmh > 3 and primary_pose and not contact_locked:
            contact_pose_frame = capture_contact_pose(frame, primary_pose, primary_bbox)
            contact_locked = True

        # --- Overlays ---
        annotated = frame.copy()
        goal_det.draw(annotated)

        if primary_pose:
            draw_skeleton(annotated, primary_pose)

        for p in players:
            draw_player_id(annotated, p["id"], p["bbox"])

        draw_ball(annotated, ball_center, ball_tracker.history)
        if ball_center:
            draw_ball_coords(annotated, ball_center)
        draw_frame_info(annotated, cam.frame_count, cam.total_frames)

        # --- Analytics payload ---
        dist = goal_det.distance_to_goal_line(ball_center) if ball_center else 0.0
        ball_3d = analytics.ball_3d_coords(ball_center, goal_det)

        payload = analytics.build_payload(
            frame_number=cam.frame_count,
            total_frames=cam.total_frames,
            ball_speed_kmh=ball_tracker.speed_kmh,
            ball_pixel=ball_center,
            distance_to_goal=dist,
            ball_3d=ball_3d,
            goal_prediction=goal_pred,
            goal_line_active=True,
            joint_angles=cached_joint_angles,
            players=[{"id": p["id"], "bbox": p["bbox"]} for p in players],
        )

        # --- Encode and broadcast ---
        # Downscale annotated frame for display to cut WebSocket payload
        h, w = annotated.shape[:2]
        if w > DISPLAY_WIDTH:
            scale = DISPLAY_WIDTH / w
            display = cv2.resize(annotated, (DISPLAY_WIDTH, int(h * scale)),
                                 interpolation=cv2.INTER_LINEAR)
        else:
            display = annotated
        frame_b64 = frame_to_b64(display)
        contact_b64 = frame_to_b64(contact_pose_frame) if contact_pose_frame is not None else None

        message = json.dumps({
            "frame": frame_b64,
            "analytics": payload,
            "contact_pose": contact_b64,
        })
        await broadcast(message)
        await asyncio.sleep(0)  # yield to event loop without artificial delay

    cam.release()
    pose_est.close()
    log.info("CV pipeline stopped")


async def main(source):
    global stop_event
    stop_event = asyncio.Event()

    async with websockets.serve(register, HOST, PORT):
        log.info(f"WebSocket server listening on ws://{HOST}:{PORT}")
        await asyncio.gather(
            cv_pipeline(source, stop_event),
            stop_event.wait(),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="CV Sports Analytics backend")
    parser.add_argument(
        "--source", default="0",
        help="Camera index (0, 1, …) or path to a video file (default: 0)",
    )
    args = parser.parse_args()

    # Convert numeric strings to int so OpenCV treats them as device indices
    source = args.source
    if source.isdigit():
        source = int(source)

    try:
        asyncio.run(main(source))
    except KeyboardInterrupt:
        log.info("Shutting down")
