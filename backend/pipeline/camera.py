import cv2


class Camera:
    def __init__(self, source=0, width=1280, height=720, fps=30):
        self.source = source
        self.width = width
        self.height = height
        self.fps = fps
        self.cap = None
        self.frame_count = 0
        self.total_frames = 0

    def open(self):
        self.cap = cv2.VideoCapture(self.source)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        self.cap.set(cv2.CAP_PROP_FPS, self.fps)
        if isinstance(self.source, str):
            self.total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        return self.cap.isOpened()

    def read(self):
        ret, frame = self.cap.read()
        if ret:
            self.frame_count += 1
        return ret, frame

    def release(self):
        if self.cap:
            self.cap.release()

    @property
    def actual_fps(self):
        return self.cap.get(cv2.CAP_PROP_FPS) if self.cap else self.fps

    def __enter__(self):
        self.open()
        return self

    def __exit__(self, *args):
        self.release()
