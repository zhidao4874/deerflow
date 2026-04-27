def outer(func):
    def inner():
        print("inner")
        func()
    return inner


@outer
def test():
    print("test")

test()


# 问题1: test函数的名字变成了装饰器内部的函数
print(test.__name__)
# 结果是：inner，也就是说，test被outer装饰了，所以test的名称变成了inner，但这显然是不合理的

# 解决方法：functiontools.wraps(func)，我们只需要使用@wraps装饰内部函数即可
from functools import wraps

def outer(func):
    @wraps(func)
    def inner():
        print("inner")
        func()
    return inner



@outer
def test():
    print("test")

print(test.__name__)


# 问题2: test函数有参数怎么半
# 很简单，只需要把inner函数的参数列表设置成*args和**kwargs即可

def outer(func):
    @wraps(func)
    def inner(*args, **kwargs):
        print(args)
        # 现在inner内部已经有所有传入的参数了，func可以自行使用
        # 注意args目前是个tuple。
        print(args[0])
        print(*args)
        print(type(args))
        func(*args, **kwargs)
    return inner

@outer
def test(a,b):
    print("a+b=", a+b)

test(1,2)



"""
最终范式
"""
def outer(func):
    @wraps(func)
    def inner(*args, **kwargs):
        # something to do
        func()
    return inner