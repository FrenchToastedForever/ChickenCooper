from flask import Flask, Response
import chickencooper.visionHandling as visionHandling

website = Flask(__name__)

def start_webserver(model, video_capture):
    video_feed(model, video_capture)
    indexhtml()
    if __name__ == '__main__':
        website.run(host='0.0.0.0', port=5000, threaded=True)
    

@website.route('/video_feed')
def video_feed(model, video_capture):
    return Response(visionHandling.mainVisionLoop(video_capture, model),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@website.route('/')
def indexhtml():
    return '<img src="/video_feed" width="640" height="480">'

