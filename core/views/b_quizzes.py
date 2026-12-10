from django.contrib import messages
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from ..forms.b_quizzes import QuizForm, ScoreForm
from ..models import Quiz, Student, Score


def quiz_list(request):
    phase = request.GET.get('phase', '')
    # 使用 annotate 统计成绩数量
    quizzes = Quiz.objects.annotate(score_count=Count('scores'))
    if phase in ['pre', 'post', 'normal']:
        quizzes = quizzes.filter(phase=phase)

    return render(request, 'core/b/quiz_list.html', {
        'quizzes': quizzes,
        'current_phase': phase,
        'phases': Quiz.PHASES
    })


def quiz_create(request):
    form = QuizForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, '测验创建成功')
        return redirect('core:quiz_list')
    return render(request, 'core/b/quiz_form.html', {'form': form, 'title': '新建测验'})


def score_entry(request, pk):
    quiz = get_object_or_404(Quiz, pk=pk)
    students = Student.objects.all()
    
    # 获取已有成绩对象，方便模板里拿 pk 和 value
    existing_scores = {s.student_id: s for s in quiz.scores.all()}

    if request.method == 'POST':
        has_error = False
        valid_data = {}
        
        # 先全部校验
        for student in students:
            val_str = request.POST.get(f'score_{student.id}', '').strip()
            if val_str:
                try:
                    val = float(val_str)
                    if val < 0 or val > quiz.full_score:
                        messages.error(request, f"【{student.name}】的得分必须在 0 到 {quiz.full_score} 之间。")
                        has_error = True
                    else:
                        valid_data[student.id] = val
                except ValueError:
                    messages.error(request, f"【{student.name}】的得分必须是有效数字。")
                    has_error = True
        
        if not has_error:
            for student_id, val in valid_data.items():
                Score.objects.update_or_create(
                    student_id=student_id,
                    quiz=quiz,
                    defaults={'value': val}
                )
            messages.success(request, '成绩录入成功')
            return redirect('core:score_entry', pk=quiz.pk)
        
        # 回显错误数据
        for s in students:
            val_str = request.POST.get(f'score_{s.id}', '').strip()
            if val_str:
                # 构造一个临时对象用于回显
                existing_scores[s.id] = type('obj', (object,), {'value': val_str, 'pk': None})

    student_data = [{'student': s, 'score': existing_scores.get(s.id)} for s in students]

    return render(request, 'core/b/score_entry.html', {
        'quiz': quiz,
        'student_data': student_data,
    })


def score_edit(request, pk):
    score = get_object_or_404(Score, pk=pk)
    form = ScoreForm(request.POST or None, instance=score)
    
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, '成绩修改成功')
        return redirect('core:score_entry', pk=score.quiz.pk)
        
    return render(request, 'core/b/score_form.html', {
        'form': form, 
        'score': score, 
        'title': f'修改成绩 - {score.student.name} ({score.quiz.title})'
    })