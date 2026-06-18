import numpy as np
from filterpy.kalman import KalmanFilter


class BallTracker:
    """Kalman filter tracker for ball position and velocity."""

    def __init__(self, fps=30):
        self.fps = fps
        self.kf = self._build_kf()
        self.initialized = False
        self.history = []          # list of (cx, cy) pixel positions
        self.speed_kmh = 0.0
        self.pixels_per_meter = 30  # calibration: updated via perspective transform

    def _build_kf(self):
        dt = 1.0 / self.fps
        kf = KalmanFilter(dim_x=4, dim_z=2)
        # State: [cx, cy, vx, vy]
        kf.F = np.array([[1, 0, dt, 0],
                         [0, 1, 0, dt],
                         [0, 0, 1,  0],
                         [0, 0, 0,  1]], dtype=float)
        kf.H = np.array([[1, 0, 0, 0],
                         [0, 1, 0, 0]], dtype=float)
        kf.R *= 10
        kf.Q *= 0.1
        kf.P *= 500
        return kf

    def update(self, center):
        """Update tracker with detected ball center [cx, cy]. Returns smoothed center."""
        z = np.array([[center[0]], [center[1]]], dtype=float)
        if not self.initialized:
            self.kf.x = np.array([[center[0]], [center[1]], [0.0], [0.0]])
            self.initialized = True
        self.kf.predict()
        self.kf.update(z)
        cx = float(self.kf.x[0])
        cy = float(self.kf.x[1])
        vx = float(self.kf.x[2])
        vy = float(self.kf.x[3])
        pixel_speed = np.hypot(vx, vy)  # pixels/frame
        meters_per_second = (pixel_speed * self.fps) / self.pixels_per_meter
        self.speed_kmh = round(meters_per_second * 3.6, 1)
        self.history.append([cx, cy])
        if len(self.history) > 60:
            self.history.pop(0)
        return [int(cx), int(cy)]

    def predict(self):
        """Return Kalman-predicted center without a measurement update."""
        if not self.initialized:
            return None
        self.kf.predict()
        return [int(self.kf.x[0]), int(self.kf.x[1])]

    def reset(self):
        self.kf = self._build_kf()
        self.initialized = False
        self.history.clear()
        self.speed_kmh = 0.0
