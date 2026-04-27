
from multiprocessing import Process, Pool, Array, Value, Manager
from select import poll

def func(a, b):
    print(a, "+", b)


def func_2(nums: Array, val: Value):
    for i in range(len(nums)):
        nums[i] += 1
    
    val.value = val.value + 1
    print("func_2", val.value)


"""
进程池提供一个指定数量的进程资源池。
当有新的进程请求进来时，如果进程池中还有空闲，则启动一个进程执行该请求。
如果资源池已经全部占用，则报警告知需等待
"""

def main():
    process = Process(target=func, args=[1, 2])
    process.start()
    process_list = [Process(target=func, args=[i, 2*i]) for i in range(5)]
    # for process in process_list:
    #     process.start()
    #     process.join()

    pool = Pool(processes=10)
    for i in range(10):
        pool.apply_async(func=func, args=[i, 2*i])

    # pool.map(func, 4)  # 只能传list
    args_list = [(i, 2*i) for i in range(10)]
    pool.starmap(func, args_list)

    # 主进程与子进程数据交互
    with Manager() as manager:
        shared_array = manager.list([1, 2, 4])
        shared_value = manager.Value('i', 3)
        res = pool.apply_async(func=func_2, args=[shared_array, shared_value])
        pool.close()   # 保证不会再有新的进程进来
        pool.join()    # 进程池所有进程执行结束后，主进程才继续执行
        res.get()
        print(shared_value.value)

if __name__ == '__main__':
    main()



