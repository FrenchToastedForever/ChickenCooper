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


def handle_door_schedule(total_count, current_time):
    """Evaluate door open/close schedule and update door_closed only after ESP32 confirmation."""
    now_time = current_time.time()
    if total_count >= config.DOOR_THRESHOLD and now_time >= config.TIME_CUTOFF and not globals.door_closed:
        if commands.send_command("CLOSE_DOOR"):
            globals.door_closed = True
    elif now_time >= config.EMERGENCY_FALLBACK_TIME and not globals.door_closed:
        if commands.send_command("CLOSE_DOOR"):
            globals.door_closed = True
            print("COOP WAS CLOSED BEFORE VERIFYING ALL CHICKENS!")
            print("CHECK ON VIDEO FEED TO VERIFY THEY ARE THERE")
            # TODO add notification integration to notify users
    elif config.OPEN_TIME <= now_time < config.TIME_CUTOFF and globals.door_closed:
        if commands.send_command("OPEN_DOOR"):
            globals.door_closed = False


def mainVisionLoop(video_capture, model):
    fps_lock = threading.Lock()
    stop_event = threading.Event()
    iteration_count = 0
    fps = 0.0

    def update_fps():
        nonlocal iteration_count, fps
        last_time = time.monotonic()
        while not stop_event.wait(1.0):
            now = time.monotonic()
            elapsed = now - last_time
            last_time = now
            with fps_lock:
                frames = iteration_count
                iteration_count = 0
                fps = frames / elapsed if elapsed > 0 else 0.0
                fps_snapshot = fps

    fps_worker = threading.Thread(target=update_fps, daemon=True)
    fps_worker.start()

    try:
        while video_capture.isOpened():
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
                handle_door_schedule(total_count, current_time)
                with fps_lock:
                    fps_display = fps
                modded_frame = cv2.putText(modded_frame, "Count: " + str(total_count), (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2, cv2.LINE_AA)
                modded_frame = cv2.putText(modded_frame, f"FPS: {fps_display:.1f}", (50, 200), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2, cv2.LINE_AA)
                ret, buffer = cv2.imencode('.jpg', modded_frame)
                if not ret:
                    continue
                with fps_lock:
                    iteration_count += 1
                yield (b'--frame\r\n'
                    b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
            # Only used in testing when there is no webui built yet
            # cv2.imshow("YOLO Inference", annotated_frame)
        # video_capture.release()
    finally:
        stop_event.set()
        fps_worker.join(timeout=2.0)
