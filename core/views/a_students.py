"""A 学生与班级管理（负责人：组长）。也是其他模块写视图的参考样例。"""
from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from ..forms.a_students import StudentForm
from ..models import Intervention, Quiz, Student


def index(request):
    return render(request, 'core/a/index.html', {
        'student_count': Student.objects.count(),
        'quiz_count': Quiz.objects.count(),
        'intervention_count': Intervention.objects.count(),
    })


def student_list(request):
    q = request.GET.get('q', '').strip()
    class_name = request.GET.get('class_name', '')
    students = Student.objects.all()
    if q:
        students = students.filter(Q(name__contains=q) | Q(student_no__contains=q))
    if class_name:
        students = students.filter(class_name=class_name)
    classes = Student.objects.values_list('class_name', flat=True).distinct().order_by('class_name')
    return render(request, 'core/a/student_list.html', {
        'students': students, 'q': q, 'class_name': class_name, 'classes': classes,
    })


def student_create(request):
    form = StudentForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, '学生已添加')
        return redirect('core:student_list')
    return render(request, 'core/a/student_form.html', {'form': form, 'title': '新增学生'})


def student_edit(request, pk):
    student = get_object_or_404(Student, pk=pk)
    form = StudentForm(request.POST or None, instance=student)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, '学生信息已更新')
        return redirect('core:student_list')
    return render(request, 'core/a/student_form.html', {'form': form, 'title': '编辑学生'})


@require_POST
def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    student.delete()
    messages.success(request, f'已删除 {student.name}')
    return redirect('core:student_list')
