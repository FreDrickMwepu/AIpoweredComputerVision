import numpy as np


class GoalPredictor:
    """
    Lightweight rule-based + trajectory goal predictor.

    Combines:
    - Ball trajectory extrapolation (Kalman history)
    - Distance and speed thresholds
    - Whether the ball is heading toward the goal area
    """

    def __init__(self, goal_detector=None, confidence_threshold=0.6):
        self.goal_detector = goal_detector
        self.confidence_threshold = confidence_threshold
        self._last_prediction = "NO GOAL"
        self._confirmed_goal = False

    def predict(self, ball_tracker, goal_detector=None):
        gd = goal_detector or self.goal_detector
        if ball_tracker is None or not ball_tracker.initialized:
            return self._last_prediction, False

        history = ball_tracker.history
        if len(history) < 3:
            return self._last_prediction, False

        # Trajectory: last 5 positions
        recent = np.array(history[-5:], dtype=float)
        vel = recent[-1] - recent[0]               # overall velocity vector
        speed = ball_tracker.speed_kmh

        # Extrapolate ball position 10 frames ahead
        future_pt = recent[-1] + vel * (10 / max(len(recent) - 1, 1))

        prediction = "NO GOAL"
        if gd is not None:
            corners = gd.corners
            goal_center = corners.mean(axis=0)
            goal_left_x = corners[:, 0].min()
            goal_right_x = corners[:, 0].max()
            goal_top_y = corners[:, 1].min()
            goal_bot_y = corners[:, 1].max()

            ball_heading_goal = (
                goal_left_x <= future_pt[0] <= goal_right_x and
                goal_top_y <= future_pt[1] <= goal_bot_y
            )
            dist = gd.distance_to_goal_line(recent[-1].astype(int))

            if self._confirmed_goal:
                prediction = "GOAL"
            elif ball_heading_goal and speed > 5 and dist < 8:
                prediction = "GOAL"
            elif gd.ball_crossed_line(recent[-1].astype(int)):
                prediction = "GOAL"
                self._confirmed_goal = True

        self._last_prediction = prediction
        return prediction, self._confirmed_goal

    def reset(self):
        self._confirmed_goal = False
        self._last_prediction = "NO GOAL"
