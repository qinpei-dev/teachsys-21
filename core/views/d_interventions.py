"""D 干预任务与执行记录（负责人：待认领）。

现在每个视图只显示“待实现”页面，保证路由能跑通。
认领后把下面的 placeholder 换成真正实现，写法参考 views/a_students.py。
"""
from django.shortcuts import render


def placeholder(request, name):
    return render(request, 'core/todo.html', {'module': 'D 干预任务与执行记录', 'view': name})


def intervention_list(request):
    return placeholder(request, 'intervention_list')


def intervention_create(request):
    return placeholder(request, 'intervention_create')


def intervention_detail(request, pk):
    return placeholder(request, 'intervention_detail')


def record_status(request, pk):
    return placeholder(request, 'record_status')
