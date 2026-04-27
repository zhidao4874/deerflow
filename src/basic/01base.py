"""
list进阶用法
"""


# 1、列表推导式
l = [1, 2, 3, 4, 5]
big_number = [i * i for i in l if i > 2]
print(big_number)



# 2、快速去重
l = [1, 2, 3, 4, 5, 1, 2, 3, 4, 5]
new_l = list(set(l))
print(new_l)



# 3、列表与函数参数
# 列表可以与 *args和 @**kwargs一起使用，形成动态传参
# *args     *list相当于传参数列表
# **kwargs  *dict相当于传带参数名的字典
def func(a, b, *args, **kwargs):
    print("a = ", a)
    print("b = ", b)
    print("args = ", args)
    print("kwargs = ", kwargs)
    """
    a =  1
    b =  2
    args =  (3, 4, 5)
    kwargs =  {}
    """


l = [1, 2, 3, 4, 5]
func(*l)

d = {"a": 1, "b": 2, "c": 3, "d": 4, "e": 5}
func(**d)
"""
a =  1
b =  2
args =  ()
kwargs =  {'c': 3, 'd': 4, 'e': 5}
"""

# 4、过滤器
l = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
new_l = list(filter(lambda x: x % 2 == 0, l))
print(new_l)

# 5、配对
l1 = [1, 2, 3, 4, 5]
l2 = [6, 7, 8, 9, 10]
new_l = list(zip(l1, l2))
print(new_l)
