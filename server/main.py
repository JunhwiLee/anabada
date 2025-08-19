import service, datetime, pytz
from flask import Flask, render_template, url_for, request
from flask_cors import CORS

import logger
from logger import msg, warning, error, debug, LogLevel

logger.set_level(LogLevel.DEBUG)
app = Flask(__name__)
CORS(app)

timezone = pytz.timezone('Asia/Seoul')

last_updated = datetime.datetime.now(timezone).replace(tzinfo=None)
scores = service.get_score()
ranks = service.get_score_and_rank(scores)
lotto = service.get_shuffle(ranks, last_updated)
logs = service.get_log(last_updated)
events = service.get_events(last_updated)

@app.route('/')
def default():
    # msg(f"{request.method} / {request.remote_addr}")
    return render_template('anabada.html', ranks=ranks, lotto=lotto, logs=logs, events=events, now=last_updated)

@app.route('/notify', methods=['POST'])
def notify():
    global scores, ranks, lotto, logs, events, last_updated
    msg("/notify called")
    last_updated = datetime.datetime.now(timezone).replace(tzinfo=None)
    scores = service.get_score()
    ranks = service.get_score_and_rank(scores)
    lotto = service.get_shuffle(ranks, last_updated)
    logs = service.get_log(last_updated)
    events = service.get_events(last_updated)
    return 'OK', 200

if __name__ == "__main__":  
    app.run(host='0.0.0.0', port=8090)#, threaded = False)

    # gunicorn -w 1 --threads=4 -b 0.0.0.0:8080 main:app
    