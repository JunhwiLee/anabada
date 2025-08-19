import os
import pymysql
from dotenv import load_dotenv
from pymysql.connections import Connection
from pymysql.cursors import Cursor, SSCursor

load_dotenv()

DB_HOST = os.getenv("DB_HOST")
DB_PORT = int(os.getenv("DB_PORT"))
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_DATABASE = os.getenv("DB_DATABASE")

ORIGINAL_PORT = int(os.getenv("ORIGINAL_PORT"))
ORIGINAL_PASSWORD = os.getenv("ORIGINAL_PASSWORD")

BATCH_SIZE = 5000  # 필요 시 1~20k 사이에서 조정

conn: Connection
__cursor: Cursor
original_conn: Connection

def open_db():
    global conn, __cursor
    conn = pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        passwd=DB_PASSWORD,
        db=DB_DATABASE,
        port=DB_PORT,
        charset="utf8mb4",
        autocommit=False,
    )
    __cursor = conn.cursor()

def close_db():
    conn.close()

def open_original_db():
    global original_conn
    original_conn = pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        passwd=ORIGINAL_PASSWORD,
        db=DB_DATABASE,
        port=ORIGINAL_PORT,
        charset="utf8mb4",
        autocommit=False,
    )

def close_original_db():
    original_conn.close()

def batch_transfer(select_sql: str, insert_sql: str, batch_size: int = BATCH_SIZE) -> int:
    """
    원본에서 서버-사이드 커서로 스트리밍 → 대상에 배치 insert.
    반환값: 처리한 총 행 수
    """
    total = 0
    src_cur: SSCursor = original_conn.cursor(SSCursor)
    dst_cur: Cursor = conn.cursor()

    src_cur.execute(select_sql)

    # FK 체크 잠시 해제
    conn.cursor().execute("SET FOREIGN_KEY_CHECKS=0")

    try:
        while True:
            rows = src_cur.fetchmany(batch_size)
            if not rows:
                break
            # rows: List[Tuple] 그대로 배치 삽입
            dst_cur.executemany(insert_sql, rows)
            total += len(rows)
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        # FK 체크 복구
        conn.cursor().execute("SET FOREIGN_KEY_CHECKS=1")
        src_cur.close()
        dst_cur.close()

    return total

def transfer_user():
    # id는 대상에서 자동증가한다고 가정하고 제외
    select_sql = """
        SELECT name, corrects, submissions, solution
        FROM user
    """
    insert_sql = """
        INSERT INTO user (name, corrects, submissions, solution)
        VALUES (%s, %s, %s, %s)
    """
    return batch_transfer(select_sql, insert_sql)

def transfer_problem():
    # 예약어 가능성 있는 컬럼은 백틱으로 감싸기
    select_sql = """
        SELECT name, problem, problem_tier, `time`, level, repeatation
        FROM problem
    """
    insert_sql = """
        INSERT INTO problem (name, problem, problem_tier, `time`, level, repeatation)
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    return batch_transfer(select_sql, insert_sql)    

if __name__ == "__main__":
    open_db()
    open_original_db()
    try:
        n_user = transfer_user()
        n_prob = transfer_problem()
        print(f"users: {n_user}, problems: {n_prob}")
    finally:
        close_db()
        close_original_db()
