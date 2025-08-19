import datetime
from dateutil.relativedelta import relativedelta

time = datetime.datetime.now()
start = datetime.datetime(time.year, time.month, 1)
end = start + relativedelta(months=1)

print(time)
print(start)
print(end)
