import cv2
import numpy as np


def build_transform(src_pts, dst_size=(720, 480)):
    """Build a perspective warp matrix from 4 source points to a rectified view."""
    w, h = dst_size
    dst_pts = np.array([[0, 0], [w, 0], [w, h], [0, h]], dtype=np.float32)
    M = cv2.getPerspectiveTransform(np.array(src_pts, dtype=np.float32), dst_pts)
    return M, dst_size


def warp_frame(frame, M, dst_size):
    return cv2.warpPerspective(frame, M, dst_size)


def pick_goal_corners(frame):
    """
    Interactive helper: click 4 corners on the frame to define the goal.
    Returns list of [x, y] points in order: TL, TR, BR, BL.
    """
    points = []
    clone = frame.copy()

    def click(event, x, y, flags, param):
        if event == cv2.EVENT_LBUTTONDOWN and len(points) < 4:
            points.append([x, y])
            cv2.circle(clone, (x, y), 5, (0, 255, 0), -1)
            cv2.imshow("Select Goal Corners (TL, TR, BR, BL)", clone)

    cv2.namedWindow("Select Goal Corners (TL, TR, BR, BL)")
    cv2.setMouseCallback("Select Goal Corners (TL, TR, BR, BL)", click)
    cv2.imshow("Select Goal Corners (TL, TR, BR, BL)", clone)
    print("Click 4 goal corners: Top-Left, Top-Right, Bottom-Right, Bottom-Left")
    while len(points) < 4:
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
    cv2.destroyWindow("Select Goal Corners (TL, TR, BR, BL)")
    return points
