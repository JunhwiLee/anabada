import os
import pymysql
from datetime import date
from dotenv import load_dotenv
from pymysql.cursors import SSCursor
import datetime

load_dotenv()

DB_HOST = os.getenv("DB_HOST")
DB_PORT = int(os.getenv("DB_PORT"))
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_DATABASE = os.getenv("DB_DATABASE")

BATCH_SIZE = 5000

def open_db():
    global conn, __cursor
    conn = pymysql.connect(host=DB_HOST, user=DB_USER, passwd = DB_PASSWORD, db=DB_DATABASE, port=DB_PORT)
    __cursor = conn.cursor()

def close_db():
    __cursor.close()
    conn.close()

def score_history():
    sql = "SELECT * FROM problem WHERE repeatation = 0"
    __cursor.execute(sql)
    problem_list = list(__cursor.fetchall())
    print(len(problem_list))

    cnt = 0
    for id, name, problem, problem_tier, time, level, repeatation in problem_list:
        cnt += 1
        user_id = get_user_id(name)
        print(cnt)
        time = max(time, datetime.datetime(1970, 1, 2, 0, 0, 0))
        if not has_score_today(user_id, time):
            scored_by_problem(user_id, problem, id, time)

def scored_by_problem(user_id: int, problem: int, problem_id: int, time: datetime.datetime):
    """
    문제를 풀어 점수를 얻었다면 score_history에 기록
    """
    add_score_history(user_id, f'{problem}번 문제 해결', 1, None, problem_id, time)

def add_score_history(
    user_id: int,
    desc: str,
    bias: int,
    event_id: int,
    problem_id: int,
    created_at: datetime.datetime
) -> None:
    """
    Score history에 점수 획득 사유 기록
    Args:
        user_id (int): 유저 식별 번호
        desc (str): 점수 획득 사유 설명
        bias (int): 획득 점수
        event_id (int): 이벤트 ID
        problem_id (int): 문제 ID
        created_at (datetime, optional): 생성 시각. None일 경우 DB 기본값(CURRENT_TIMESTAMP) 사용
    """

    sql = """
        INSERT INTO score_history
            (user_id, `desc`, bias, event_id, problem_id, created_at)
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    params = (user_id, desc, bias, event_id, problem_id, created_at)

    __cursor.execute(sql, params)
    conn.commit()

def get_user(user_id: int):
    sql = 'SELECT name FROM user WHERE id = %s'
    __cursor.execute(sql, user_id)
    return __cursor.fetchall()[0]

def get_user_id(name: str) -> int:
    sql = "SELECT id FROM user WHERE name = %s"
    __cursor.execute(sql, name)
    return __cursor.fetchone()[0]

def has_score_today(user_id: int, time: datetime) -> bool:
    """
    오늘 문제를 풀어서 점수를 얻었는지 확인
    Args:
        name (str): 사용자 아이디
        problem (int): 문제 번호
    Returns:
        bool: 사용자가 오늘 이미 점수를 얻었다면 True 반환
    """
    problems = get_score_gained_today(user_id, time)
    return len(problems) != 0

def get_score_gained_today(user_id: int, time: datetime.datetime):
    sql = """
        SELECT * FROM score_history 
        WHERE user_id = %s
        AND created_at >= %s 
        AND created_at < %s 
        AND event_id IS NULL 
        AND problem_id IS NOT NULL
    """

    today = datetime.datetime(time.year, time.month, time.day)
    tomorrow = today + datetime.timedelta(days=1)

    __cursor.execute(sql, (user_id, today, tomorrow))
    return __cursor.fetchall()

if __name__ == "__main__":
    open_db()
    # time = datetime.datetime.now()
    # print(max(time, datetime.datetime(1970, 1, 1)))
    score_history()
    close_db()