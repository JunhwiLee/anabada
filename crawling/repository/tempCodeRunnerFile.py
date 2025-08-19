def get_score_history_today():
    sql = 'SELECT * FROM problem WHERE time >= %s AND time < %s'
    time = datetime.datetime.now()
    today = datetime.datetime(time.year, time.month, time.day)
    tomorrow = today + datetime.timedelta(days=1)

    original_cursor.execute(sql, (today, tomorrow))
    return original_cursor.fetchall()