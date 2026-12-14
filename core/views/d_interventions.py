"""D 干预任务与执行记录（负责人：朱乙鑫）。"""
from django.contrib import messages
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from ..forms.d_interventions import InterventionForm, RecordStatusForm
from ..models import Intervention, InterventionRecord


def intervention_list(request):
    """列出全部干预任务，可按类型筛选。"""
    interventions = (
        Intervention.objects
        .select_related('pre_quiz', 'post_quiz')
        .annotate(
            total=Count('records'),
            done=Count('records', filter=Q(records__status='done')),
        )
    )

    type_ = request.GET.get('type', '').strip()
    if type_ in dict(Intervention.TYPES):
        interventions = interventions.filter(type=type_)

    return render(request, 'core/d/intervention_list.html', {
        'interventions': interventions,
        'types': Intervention.TYPES,
        'type': type_,
    })


def intervention_create(request):
    """新建干预任务，成功后跳到任务详情。"""
    form = InterventionForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        intervention = form.save()
        messages.success(request, f'干预任务「{intervention.title}」已创建')
        return redirect('core:intervention_detail', pk=intervention.pk)
    return render(request, 'core/d/intervention_form.html', {
        'form': form,
        'title': '新建干预任务',
    })


def intervention_detail(request, pk):
    """显示任务信息和执行记录；未结束的记录可以就地更新状态。"""
    intervention = get_object_or_404(
        Intervention.objects.select_related('pre_quiz', 'post_quiz'), pk=pk,
    )
    records = list(
        intervention.records
        .select_related('student')
        .order_by('student__student_no')
    )

    done_count = 0
    for record in records:
        record.is_final = record.status in InterventionRecord.FINAL
        if record.status == 'done':
            done_count += 1
        if not record.is_final:
            record.status_form = RecordStatusForm(instance=record, auto_id=False)

    return render(request, 'core/d/intervention_detail.html', {
        'intervention': intervention,
        'records': records,
        'done_count': done_count,
    })


@require_POST
def record_status(request, pk):
    """更新一条执行记录；已完成/已取消的记录锁定，不再修改。"""
    record = get_object_or_404(
        InterventionRecord.objects.select_related('student', 'intervention'), pk=pk,
    )

    if record.status in InterventionRecord.FINAL:
        messages.error(request, '已结束的记录不能再修改')
        return redirect('core:intervention_detail', pk=record.intervention_id)

    form = RecordStatusForm(request.POST, instance=record)
    if form.is_valid():
        form.save()
        messages.success(request, f'{record.student.name} 的执行记录已更新')
    else:
        messages.error(request, '更新失败，请重新选择状态')
    return redirect('core:intervention_detail', pk=record.intervention_id)
