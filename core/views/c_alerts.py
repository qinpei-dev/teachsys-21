"""C 预警筛选（负责人：待认领）。

现在每个视图只显示“待实现”页面，保证路由能跑通。
认领后把下面的 placeholder 换成真正实现，写法参考 views/a_students.py。
"""
from django.shortcuts import render


def placeholder(request, name):
    return render(request, 'core/todo.html', {'module': 'C 预警筛选', 'view': name})


def alert_list(request):
    return placeholder(request, 'alert_list')


def alert_assign(request):
    return placeholder(request, 'alert_assign')
