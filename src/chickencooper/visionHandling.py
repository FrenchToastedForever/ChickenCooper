import logging
import cv2
from ultralytics import YOLO
import chickencooper.globals as globals
import time
import chickencooper.commands as commands
import chickencooper.config as config
import threading
from datetime import datetime

cutoff = config.TIME_CUTOFF
logger = logging.getLogger(__name__)
fallback_time = config.EMERGENCY_FALLBACK_TIME

iteration_count = 0
fps = 0

def mainVisionLoop(video_capture, model):
    # Run on different threads
    vision_processing_worker = threading.Thread(target=vision_processor)
    fps_worker = threading.Thread(target=update_fps)
    vision_processing_worker.start()
    fps_worker.start()
    def vision_processor():
        while video_capture.isOpened():
            global iteration_count, fps
            iteration_count = iteration_count + 1
            sucess, frame = video_capture.read()
            if not sucess:
                break
            results = model.predict(
                source=frame,
                classes=[0], # Will Probaly be 0 if trained on your own coop data/videos
                # Todo train model on coop videos
                conf=0.30,
                verbose=False
            )
            for r in results:
                modded_frame = r.plot() # type: ignore
                total_count = len(r.boxes)
                globals.total_count = total_count
                current_time = datetime.now()
                if total_count>=config.DOOR_THRESHOLD and current_time.time() >= cutoff:
                    commands.send_command("CLOSE_DOOR")
                elif current_time.time() >= fallback_time:
                    commands.send_command("CLOSE_DOOR")
                    print(f"COOP WAS CLOSED BEFORE VERIFYING ALL CHICKENS!")
                    print(f"CHECK ON VIDEO FEED TO VERIFY THEY ARE THERE")
                    # TODO add notification integration to notify users
                modded_frame = cv2.putText(modded_frame, "Count: " + str(total_count), (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2, cv2.LINE_AA)
                modded_frame = cv2.putText(modded_frame, "FPS: " + str(fps), (50, 200), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2, cv2.LINE_AA)
                ret, buffer = cv2.imencode('.jpg', modded_frame)
                if not ret:
                    continue
                yield (b'--frame\r\n'
                    b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
            # Only used in testing when there is no webui built yet
            # cv2.imshow("YOLO Inference", annotated_frame)
        # video_capture.release() 
    def update_fps():
        global iteration_count, fps
        
        fps = iteration_count
        print("FPS COUNT: " + fps)
        iteration_count = 0