import numpy as np
import cv2


class GoalDetector:
    """
    Goal-line detection using manually defined goal corners.

    goal_corners: list of 4 (x, y) pixel points in order:
        [top-left, top-right, bottom-right, bottom-left]
    real_goal_width_m / real_goal_height_m: FIFA standard goal dimensions.
    """

    FIFA_GOAL_WIDTH_M = 7.32
    FIFA_GOAL_HEIGHT_M = 2.44

    def __init__(self, goal_corners=None, frame_width=1280, frame_height=720):
        self.frame_width = frame_width
        self.frame_height = frame_height
        if goal_corners is not None:
            self.set_goal(goal_corners)
        else:
            # Default: assume goal spans middle third of frame
            w, h = frame_width, frame_height
            self.set_goal([
                [int(w * 0.35), int(h * 0.25)],
                [int(w * 0.65), int(h * 0.25)],
                [int(w * 0.65), int(h * 0.60)],
                [int(w * 0.35), int(h * 0.60)],
            ])

    def set_goal(self, corners):
        self.corners = np.array(corners, dtype=np.float32)
        real_w = self.FIFA_GOAL_WIDTH_M
        real_h = self.FIFA_GOAL_HEIGHT_M
        self.dst_pts = np.array([
            [0, 0],
            [real_w, 0],
            [real_w, real_h],
            [0, real_h],
        ], dtype=np.float32)
        self.M = cv2.getPerspectiveTransform(self.corners, self.dst_pts)
        # pixels per meter for ball tracker calibration
        pixel_width = np.linalg.norm(self.corners[1] - self.corners[0])
        self.pixels_per_meter = pixel_width / self.FIFA_GOAL_WIDTH_M

    def pixel_to_world(self, pixel_pt):
        """Map a pixel coordinate to real-world metres (X, Y on the goal plane)."""
        pt = np.array([[pixel_pt]], dtype=np.float32)
        world = cv2.perspectiveTransform(pt, self.M)[0][0]
        return float(world[0]), float(world[1])

    def distance_to_goal_line(self, ball_pixel, camera_height_m=1.0):
        """
        Estimate straight-line distance from ball to goal line in metres.
        Uses the goal width as a scale reference + a fixed camera height.
        """
        pixel_width = np.linalg.norm(self.corners[1] - self.corners[0])
        if pixel_width < 1:
            return 0.0
        # Goal centre bottom pixel
        goal_base = (self.corners[2] + self.corners[3]) / 2
        ball = np.array(ball_pixel, dtype=float)
        pixel_dist = np.linalg.norm(ball - goal_base)
        metres = pixel_dist / self.pixels_per_meter
        return round(metres, 2)

    def ball_crossed_line(self, ball_pixel, threshold_px=10):
        """True if ball pixel is below/inside the goal-bottom edge."""
        goal_bottom_y = (self.corners[2][1] + self.corners[3][1]) / 2
        return ball_pixel[1] >= goal_bottom_y - threshold_px

    def draw(self, frame, color=(0, 255, 0), thickness=2):
        pts = self.corners.astype(np.int32).reshape((-1, 1, 2))
        cv2.polylines(frame, [pts], isClosed=True, color=color, thickness=thickness)
