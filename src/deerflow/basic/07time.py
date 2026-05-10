"""
time
偏底层，常用于获取时间戳，一个time.time()就足够了
"""

import time

# 1. 获取当前时间戳，浮点数，单位秒
start = time.time()

# 2. 获取当前时间，struct_time格式，这个格式不常用。
local_time = time.localtime()
print(local_time)
"""
time.struct_time(tm_year=2026, tm_mon=5, tm_mday=10, tm_hour=14, tm_min=22, tm_sec=30, tm_wday=6, tm_yday=130, tm_isdst=0)
"""

# 3. 将struct_time转化为指定格式的字符串
readable_time = time.strftime("%Y-%m-%d %H:%M:%S", local_time)
print(readable_time)


"""
datetime非常好用，可以获得直接可读的时间字符串，还可以计算时间偏移

"""
import datetime

# 1. 获取当前时间，返回datetime.datetime对象
print(datetime.datetime.now())
print(type(datetime.datetime.now()))
print(str(datetime.datetime.now()))
# 2026-05-10 14:27:22.232635


# 2. 字符串转datetime.datetime对象
time_str = "2026-05-10 14:27:22"
time_datetime = datetime.datetime.strptime(time_str, "%Y-%m-%d %H:%M:%S")
print(time_datetime)


# 3. 有了datetime.datetime对象，就可以做时间格式转换和时间偏移计算
# 格式转换
time_datetime_another_format = datetime.datetime.strftime(time_datetime, "%Y/%m/%d %H/%M/%S")
print(time_datetime_another_format)
# 2026/05/10 14/27/22

# 时间偏移
time_datetime_add_delta = time_datetime + datetime.timedelta(days=2, hours=1, seconds=32)
print(time_datetime_add_delta)
print(datetime.datetime.strftime(time_datetime_add_delta, "%Y-%m-%d %H:%M:%S"))
# 2026-05-12 15:27:54
# 2026-05-12 15:27:54

