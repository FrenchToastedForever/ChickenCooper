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
        return (
            '<body style="margin: 0; overflow: hidden; background: #000;">'
            '<img src="/video_feed" style="width: 100vw; height: 100vh; object-fit: contain; display: block;">'
            '</body>'
        )
    print("Base URL: http://127.0.0.1:5000/")
    website.run(host='0.0.0.0', port=5000, threaded=True)



