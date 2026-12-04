import logging
import cv2
from ultralytics import YOLO

logger = logging.getLogger(__name__)

def mainVisionLoop(video_capture, model):
    while video_capture.isOpened():
        sucess, frame = video_capture.read()
        if not sucess:
            break
        results = model.predict(
            source=frame,
            classes=[14], # Will Probaly be 0 if trained on your own coop data/videos
            # Todo train model on coop videos
            conf=0.5,
            verbose=False
        )
        for r in results:
            modded_frame = r.plot() # type: ignore
            ret, buffer = cv2.imencode('.jpg', modded_frame)
            if not ret:
                continue
            yield (b'--frame\r\n'
                b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
        # Only used in testing when there is no webui built yet
        # cv2.imshow("YOLO Inference", annotated_frame)
        video_capture.release()