import cv2
import logging
import chickencooper.webserver as webserver
from ultralytics import YOLO
import chickencooper.visionHandling as visionHandling

logger = logging.getLogger(__name__)

video_capture = cv2.VideoCapture(0) # Todo add config options
model = YOLO("yolo26n.pt")

def main() -> None:
    logging.basicConfig(filename='Log.log', level=logging.INFO) # TODO MAKE A CONFIG FOR LEVEL AND ADD TIMESTAMPS
    # for annotatedFrame in visionHandling.mainVisionLoop(video_capture, model):
        
    #     cv2.imshow("Bock bock", annotatedFrame)
    #     if cv2.waitKey(1) & 0xFF == ord('q'):
    #         break
    # cv2.destroyAllWindows()
    webserver.start_webserver(model, video_capture)
    
if __name__ == "__main__":
    main()

    
        
        

    
