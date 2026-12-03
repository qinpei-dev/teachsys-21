"""C 预警筛选（负责人：刘伊言）。

现在每个视图只显示“待实现”页面，保证路由能跑通。
认领后把下面的 placeholder 换成真正实现，写法参考 views/a_students.py。
"""
from django.contrib import messages
from django.db.models import Avg
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from ..forms.c_alerts import AlertForm
from ..models import Score, Intervention, InterventionRecord


def alert_list(request):
    form = AlertForm(request.GET)
    alert_scores = None
    avg_score = None
    alert_count = 0

    if form.is_valid():
        quiz = form.cleaned_data["quiz"]
        threshold = form.cleaned_data["threshold"]
        alert_scores = (
            Score.objects
            .filter(quiz=quiz, value__lt=threshold)
            .select_related("student")
            .order_by("value")
        )
        alert_count = alert_scores.count()
        agg_result = Score.objects.filter(quiz=quiz).aggregate(avg=Avg("value"))
        avg_score = agg_result["avg"]

    interventions = Intervention.objects.all()

    return render(request, "core/c/alert_list.html", {
        "form": form,
        "alert_scores": alert_scores,
        "avg_score": avg_score,
        "alert_count": alert_count,
        "interventions": interventions,
    })


@require_POST
def alert_assign(request):
    student_ids = request.POST.getlist("student_ids")
    intervention_id = request.POST.get("intervention")

    if not student_ids or not intervention_id:
        messages.error(request, "请勾选学生并选择干预任务")
        return redirect("core:alert_list")

    intervention = get_object_or_404(Intervention, pk=intervention_id)

    new_cnt = 0
    exist_cnt = 0
    for sid in student_ids:
        obj, created = InterventionRecord.objects.get_or_create(
            intervention=intervention,
            student_id=sid
        )
        if created:
            new_cnt += 1
        else:
            exist_cnt += 1

    messages.success(request, f"新加入 {new_cnt} 人，{exist_cnt} 人已在该任务中")
    return redirect("core:intervention_detail", pk=intervention.pk)