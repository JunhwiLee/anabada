import db, datetime, random, os
from dotenv import load_dotenv
load_dotenv()

RANDOM_SEED = os.getenv("RANDOM_SEED")

def get_score():
    now = datetime.datetime.now()
    year = now.year
    month = now.month
    json = get_score_by_month(year, month)
    res = get_score_by_event(year, month)
    for e in res:
        if not e in json:
            json[e] = 0
        json[e] += res[e]
    bias = get_bias()
    for e in bias:
        if bias[e] == 0: continue
        if not e in json:
            json[e] = 0
        json[e] += bias[e]
    return json

def get_score_and_rank(json):
    data = [(name, score) for name, score in json.items()]
    data.sort(key=lambda x : (-x[1], x[0]))
    return data

def get_shuffle(ranks, now):
    year = now.year
    month = now.month
    seed = f'{RANDOM_SEED}-{year * 100 + month}'
    weighted_user = []
    total = 0
    for name, score in ranks:
        total += score
        weighted_user.extend([(name, score)] * int(score ** 1.05))
    seed = seed + f'-{total}'
    random.seed(seed)
    random.shuffle(weighted_user)
    shuffled = list(dict.fromkeys(weighted_user))
    res = [(name, score) for name, score in shuffled]
    return res

def get_log(now):
    year = now.year
    month = now.month
    return db.get_log_by_month(year, month)

def get_score_by_month(year, month):
    data = {}
    for day in range(1, 31+1):
        res = db.get_score_by_day(year, month, day)
        s = set(e[0] for e in res)
        for e in s:
            if not e in data:
                data[e] = 0
            data[e] += 1
    return data

def get_score_by_event(year, month):
    data = {}
    for event in db.get_event_by_month(year, month):
        res = db.get_score_by_problem_and_period(year, month, event[2], event[3], event[4])
        s = set(e[0] for e in res)
        for e in s:
            if not e in data:
                data[e] = 0
            data[e] += 1
    return data


def get_events(now):
    year = now.year
    events = db.get_event_by_month(year, 0) # month=0
    distinct_events = []
    names = set()
    for event in events:
        if event[1] in names:
            continue
        names.add(event[1])
        distinct_events.append(event)
    ended = [e for e in distinct_events if now > e[3]]
    ongoing_upcoming = [e for e in distinct_events if now <= e[3]]

    ended.sort(key=lambda e: -e[2].timestamp())  # 종료된 이벤트는 시작 시간 내림차순
    ongoing_upcoming.sort(key=lambda e: (now < e[2], e[2].timestamp()))  # 진행 중 + 예정된 이벤트 정렬

    return ongoing_upcoming + ended

def get_bias():
    data = {}
    for e in db.get_bias():
        data[e[0]] = e[1]
    return data
