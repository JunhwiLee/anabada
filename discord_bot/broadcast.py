import requests

def notify():
    requests.post("http://server:8090/notify")