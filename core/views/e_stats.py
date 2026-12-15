"""E 效果评价统计。"""
from django.db.models import Avg, Count, Max, Min, Q
from django.shortcuts import get_object_or_404, render

from ..models import Intervention, Quiz, Score


def _score_distribution(scores_dict, full_score):
    """根据分数字典计算五档分布，返回 [(label, count, percent), ...]。"""
    bands = [
        ('<60', 0, 60),
        ('60–69', 60, 70),
        ('70–79', 70, 80),
        ('80–89', 80, 90),
        ('≥90', 90, full_score + 1),
    ]
    values = list(scores_dict.values())
    total = len(values)
    result = []
    for label, low, high in bands:
        if label == '≥90':
            count = sum(1 for v in values if v >= low)
        else:
            count = sum(1 for v in values if low <= v < high)
        percent = round(count / total * 100, 1) if total > 0 else 0
        result.append((label, count, percent))
    return result


def build_report(intervention):
    """
    根据干预任务构建报告数据，返回字典。
    方便视图调用和单元测试。
    """
    result = {
        'intervention': intervention,
        'has_post': intervention.post_quiz is not None,
        'pre_avg': None,
        'post_avg': None,
        'avg_gain': None,
        'improved_count': 0,
        'declined_count': 0,
        'compare_count': 0,
        'missing_count': 0,
        'pre_dist': [],
        'post_dist': [],
        'student_rows': [],
        'ref_pre_avg': None,
        'ref_post_avg': None,
        'ref_count': 0,
    }

    if not intervention.post_quiz:
        return result

    pre_quiz = intervention.pre_quiz
    post_quiz = intervention.post_quiz

    # 干预对象学生
    records = intervention.records.select_related('student')
    intervention_student_ids = set(records.values_list('student_id', flat=True))

    # 取前测、后测成绩
    pre_scores = {
        s.student_id: s.value
        for s in Score.objects.filter(quiz=pre_quiz, student_id__in=intervention_student_ids)
    }
    post_scores = {
        s.student_id: s.value
        for s in Score.objects.filter(quiz=post_quiz, student_id__in=intervention_student_ids)
    }

    # 只有前后测都有成绩的学生进入对比
    compare_student_ids = set(pre_scores.keys()) & set(post_scores.keys())
    missing_count = len(intervention_student_ids) - len(compare_student_ids)

    compare_count = len(compare_student_ids)
    result['compare_count'] = compare_count
    result['missing_count'] = missing_count

    if compare_count == 0:
        return result

    pre_values = [pre_scores[sid] for sid in compare_student_ids]
    post_values = [post_scores[sid] for sid in compare_student_ids]

    pre_avg = round(sum(pre_values) / compare_count, 1)
    post_avg = round(sum(post_values) / compare_count, 1)
    avg_gain = round(post_avg - pre_avg, 1)

    improved_count = sum(1 for sid in compare_student_ids if post_scores[sid] > pre_scores[sid])
    declined_count = sum(1 for sid in compare_student_ids if post_scores[sid] < pre_scores[sid])

    result['pre_avg'] = pre_avg
    result['post_avg'] = post_avg
    result['avg_gain'] = avg_gain
    result['improved_count'] = improved_count
    result['declined_count'] = declined_count

    # 分数段分布
    pre_compare = {sid: pre_scores[sid] for sid in compare_student_ids}
    post_compare = {sid: post_scores[sid] for sid in compare_student_ids}
    result['pre_dist'] = _score_distribution(pre_compare, pre_quiz.full_score)
    result['post_dist'] = _score_distribution(post_compare, post_quiz.full_score)

    # 学生明细表
    student_rows = []
    for record in records:
        sid = record.student_id
        pre_val = pre_scores.get(sid)
        post_val = post_scores.get(sid)
        if pre_val is not None and post_val is not None:
            change = round(post_val - pre_val, 1)
        else:
            change = None
        student_rows.append({
            'student': record.student,
            'pre': pre_val,
            'post': post_val,
            'change': change,
        })
    result['student_rows'] = student_rows

    # 参考对照：参加了前后测但没参加该干预的学生
    all_pre = {s.student_id: s.value for s in Score.objects.filter(quiz=pre_quiz)}
    all_post = {s.student_id: s.value for s in Score.objects.filter(quiz=post_quiz)}
    ref_ids = set(all_pre.keys()) & set(all_post.keys()) - intervention_student_ids
    ref_count = len(ref_ids)
    result['ref_count'] = ref_count
    if ref_count > 0:
        ref_pre_avg = round(sum(all_pre[sid] for sid in ref_ids) / ref_count, 1)
        ref_post_avg = round(sum(all_post[sid] for sid in ref_ids) / ref_count, 1)
        result['ref_pre_avg'] = ref_pre_avg
        result['ref_post_avg'] = ref_post_avg

    return result


def intervention_report(request, pk):
    intervention = get_object_or_404(Intervention, pk=pk)
    report = build_report(intervention)
    return render(request, 'core/e/report.html', report)


def stats_overview(request):
    # 测验统计：录入人数、平均分、最高分、最低分、及格率
    quizzes = Quiz.objects.annotate(
        score_count=Count('scores'),
        avg_score=Avg('scores__value'),
        max_score=Max('scores__value'),
        min_score=Min('scores__value'),
    ).order_by('-date')

    # 计算及格率（得分 >= 满分×0.6）
    quiz_rows = []
    for quiz in quizzes:
        pass_count = 0
        if quiz.score_count > 0:
            pass_count = Score.objects.filter(
                quiz=quiz, value__gte=quiz.full_score * 0.6
            ).count()
        pass_rate = round(pass_count / quiz.score_count * 100, 1) if quiz.score_count > 0 else 0
        quiz_rows.append({
            'quiz': quiz,
            'score_count': quiz.score_count,
            'avg_score': round(quiz.avg_score, 1) if quiz.avg_score is not None else None,
            'max_score': round(quiz.max_score, 1) if quiz.max_score is not None else None,
            'min_score': round(quiz.min_score, 1) if quiz.min_score is not None else None,
            'pass_rate': pass_rate,
        })

    # 干预任务统计：对象人数、完成率
    interventions = Intervention.objects.annotate(
        record_count=Count('records'),
        done_count=Count('records', filter=Q(records__status='done')),
    ).order_by('-created_at')

    intervention_rows = []
    for iv in interventions:
        completion_rate = round(iv.done_count / iv.record_count * 100, 1) if iv.record_count > 0 else 0
        intervention_rows.append({
            'intervention': iv,
            'record_count': iv.record_count,
            'completion_rate': completion_rate,
        })

    return render(request, 'core/e/stats.html', {
        'quiz_rows': quiz_rows,
        'intervention_rows': intervention_rows,
    })
