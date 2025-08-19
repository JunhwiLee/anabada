import requests, os
from dotenv import load_dotenv
load_dotenv()

BOT_BROADCAST_URL = os.getenv("BOT_BROADCAST_URL")
BOT_TOKEN = os.getenv("BOT_TOKEN")
SITE_URL = os.getenv("SITE_URL")

def broadcast(lotto):
    message = [
        "추첨 결과가 바뀌었습니다.",
        f"{SITE_URL} 에서 자세히 확인하세요!",
        ""
    ]
    for i in range(min(10, len(lotto))):
        message.append(f"{i+1}. `{lotto[i][0]}`: {lotto[i][1]} 문제")
    # message.append("") # padding / deprecated / discord remove last empty line

    header = {
        "Content-Type": "application/json",
        "Authorization": f"Bot {BOT_TOKEN}",
    }
    content = {
        "content": "\n".join(message)
    }

    requests.post(BOT_BROADCAST_URL, headers=header, json=content)

def notify():
    requests.post("http://server:8090/notify")
