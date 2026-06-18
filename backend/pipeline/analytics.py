import numpy as np
from collections import deque


class Analytics:
    """Aggregates per-frame metrics into the analytics payload."""

    def __init__(self, fps=30, speed_smooth_frames=5):
        self.fps = fps
        self._speed_window = deque(maxlen=speed_smooth_frames)
        self.peak_speed_kmh = 0.0

    def update_speed(self, speed_kmh):
        self._speed_window.append(speed_kmh)
        smoothed = round(float(np.mean(self._speed_window)), 1)
        if smoothed > self.peak_speed_kmh:
            self.peak_speed_kmh = smoothed
        return smoothed

    def ball_3d_coords(self, ball_pixel, goal_detector, camera_z_m=10.0):
        """
        Estimate 3D coordinates (X, Y, Z) of the ball.
        X/Y come from perspective transform; Z is estimated from apparent size.
        """
        if ball_pixel is None or goal_detector is None:
            return None
        x_m, y_m = goal_detector.pixel_to_world(ball_pixel)
        dist = goal_detector.distance_to_goal_line(ball_pixel)
        return {
            "x": round(x_m, 2),
            "y": round(y_m, 2),
            "z": round(dist, 2),
        }

    def build_payload(
        self,
        frame_number,
        total_frames,
        ball_speed_kmh,
        ball_pixel,
        distance_to_goal,
        ball_3d,
        goal_prediction,
        goal_line_active,
        joint_angles,
        players,
    ):
        smoothed_speed = self.update_speed(ball_speed_kmh)
        return {
            "frame_number": frame_number,
            "total_frames": total_frames,
            "shot_speed_kmh": smoothed_speed,
            "peak_speed_kmh": self.peak_speed_kmh,
            "ball_pixel": ball_pixel,
            "distance_to_goal_m": distance_to_goal,
            "ball_3d": ball_3d,
            "goal_prediction": goal_prediction,
            "goal_line_active": goal_line_active,
            "joint_angles": joint_angles,
            "players": players,
        }
