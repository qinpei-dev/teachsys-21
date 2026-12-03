"""B 测验与成绩录入（负责人：待认领）。

现在每个视图只显示“待实现”页面，保证路由能跑通。
认领后把下面的 placeholder 换成真正实现，写法参考 views/a_students.py。
"""
from django.shortcuts import render


def placeholder(request, name):
    return render(request, 'core/todo.html', {'module': 'B 测验与成绩录入', 'view': name})


def quiz_list(request):
    return placeholder(request, 'quiz_list')


def quiz_create(request):
    return placeholder(request, 'quiz_create')


def score_entry(request, pk):
    return placeholder(request, 'score_entry')


def score_edit(request, pk):
    return placeholder(request, 'score_edit')
