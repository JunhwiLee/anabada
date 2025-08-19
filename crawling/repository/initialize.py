import os, pymysql, datetime
from dotenv import load_dotenv
from pymysql.connections import Connection
from pymysql.cursors import Cursor

load_dotenv()

DB_HOST = os.getenv("DB_HOST")
DB_PORT = int(os.getenv("DB_PORT"))
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_DATABASE = os.getenv("DB_DATABASE")

conn: Connection
__cursor: Cursor

def open_db():
    global conn, __cursor
    conn = pymysql.connect(host=DB_HOST, user=DB_USER, passwd = DB_PASSWORD, db=DB_DATABASE, port=DB_PORT)
    __cursor = conn.cursor()

def close_db():
    __cursor.close()
    conn.close()

def delete_event():
    sql = 'DELETE FROM event'
    __cursor.execute(sql)
    conn.commit()

def delete_event_problem():
    sql = 'DELETE FROM event_problem'
    __cursor.execute(sql)
    conn.commit()

def delete_problem():
    sql = 'DELETE FROM problem'
    __cursor.execute(sql)
    conn.commit()

def delete_ranked_users():
    sql = 'DELETE FROM ranked_users'
    __cursor.execute(sql)
    conn.commit()

def delete_ranking_boards():
    sql = 'DELETE FROM ranking_boards'
    __cursor.execute(sql)
    conn.commit()

def delete_score_history():
    sql = 'DELETE FROM score_history'
    __cursor.execute(sql)
    conn.commit()

def delete_user_bias_total():
    sql = 'DELETE FROM user_bias_total'
    __cursor.execute(sql)
    conn.commit()

def delete_user():
    sql = 'DELETE FROM user'
    __cursor.execute(sql)
    conn.commit()

def delete_all():
    delete_score_history()
    delete_ranked_users()
    delete_ranking_boards()
    delete_problem()
    delete_user_bias_total()
    delete_event_problem()
    delete_event()
    delete_user()

open_db()
delete_ranked_users()
delete_ranking_boards()
close_db()