from functools import wraps
import os, pymysql, time
from dotenv import load_dotenv
load_dotenv()

DB_HOST = os.getenv("DB_HOST")
DB_PORT = int(os.getenv("DB_PORT"))
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_DATABASE = os.getenv("DB_DATABASE")   

conn = pymysql.connect(host=DB_HOST, user=DB_USER, passwd = DB_PASSWORD, db=DB_DATABASE, port=DB_PORT)

__cursor = conn.cursor()

def retry_on_failure(func):
    """ DB 연결이 끊기면 자동으로 재연결하는 데코레이터 """
    @wraps(func)
    def wrapper(*args, **kwargs):
        global conn, __cursor
        retries = 3  # 최대 3번 재시도
        delay = 2  # 재시도 간격 (초)
        
        for attempt in range(retries):
            try:
                return func(*args, **kwargs)
            except (pymysql.err.OperationalError, pymysql.err.InterfaceError) as e:
                print(f"DB 연결 오류 발생: {e}, {attempt+1}번째 재시도 중...")
                time.sleep(delay)

                # 기존 연결 닫고 재연결
                try:
                    if conn:
                        conn.close()
                    conn = pymysql.connect(host=DB_HOST, user=DB_USER, passwd=DB_PASSWORD, db=DB_DATABASE, port=DB_PORT)
                    __cursor = conn.cursor()
                    print("DB 재연결 성공")
                except Exception as e:
                    print(f"DB 재연결 실패: {e}")
        
        raise Exception("DB 연결 복구 실패")
    
    return wrapper

def close():
    __cursor.close()
    conn.close()

@retry_on_failure
def get_event():
    sql = "SELECT * FROM event"
    rows = __cursor.execute(sql)
    return __cursor.fetchall()

@retry_on_failure
def truncate_event():
    sql = "DELETE FROM event"
    rows =  __cursor.execute(sql)
    sql = "ALTER TABLE event AUTO_INCREMENT = 1;"
    __cursor.execute(sql)
    conn.commit()
    return rows

@retry_on_failure
def add_event(description, start_time, end_time, problem_id):
    sql = "INSERT INTO event (description, start_time, end_time, problem_id) VALUES (%s, %s, %s, %s)"
    rows = __cursor.execute(sql, (description, start_time, end_time, problem_id))
    conn.commit()
    return rows

@retry_on_failure
def delete_event_by_id(id):
    sql = "DELETE FROM event WHERE id = %s"
    rows = __cursor.execute(sql, (id))
    conn.commit()
    return rows

@retry_on_failure
def delete_event_by_description(description):
    sql = "DELETE FROM event WHERE description = %s"
    rows = __cursor.execute(sql, (description))
    conn.commit()
    return rows

@retry_on_failure
def get_member():
    sql = "SELECT name, bias FROM member"
    rows = __cursor.execute(sql)
    return __cursor.fetchall()

@retry_on_failure
def add_member(name):
    sql = "INSERT INTO member (name, bias) VALUES (%s, 0)"
    rows = __cursor.execute(sql, (name))
    conn.commit()
    return __cursor.fetchall()

@retry_on_failure
def truncate_member():
    sql = "DELETE FROM member"
    rows =  __cursor.execute(sql)
    sql = "ALTER TABLE member AUTO_INCREMENT = 1;"
    __cursor.execute(sql)
    conn.commit()
    return rows

@retry_on_failure
def delete_member(name):
    sql = "DELETE FROM member WHERE name = %s"
    rows = __cursor.execute(sql, (name))
    conn.commit()
    return rows

@retry_on_failure
def update_bias(name, bias):
    sql = "UPDATE member SET bias = %s WHERE name = %s"
    rows = __cursor.execute(sql, (bias, name))
    conn.commit()
    return rows

@retry_on_failure
def add_bias(name, bias):
    sql = "UPDATE member SET bias = bias + %s WHERE name = %s"
    rows = __cursor.execute(sql, (bias, name))
    conn.commit()
    return rows

@retry_on_failure
def clear_bias():
    sql = "UPDATE member SET bias = 0"
    rows = __cursor.execute(sql)
    conn.commit()
    return rows