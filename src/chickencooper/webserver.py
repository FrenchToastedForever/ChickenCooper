from flask import Flask, Response, request
import chickencooper.visionHandling as visionHandling

website = Flask(__name__)

def start_webserver(model, video_capture):
    @website.route('/video_feed')
    def video_feed():
        return Response(visionHandling.mainVisionLoop(video_capture, model),
                        mimetype='multipart/x-mixed-replace; boundary=frame')

    @website.route('/')
    def indexhtml():
        return '<img src="/video_feed" width="640" height="480">'
    print("Base URL: http://127.0.0.1:5000/")
    website.run(host='0.0.0.0', port=5000, threaded=True)



