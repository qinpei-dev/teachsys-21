from django.urls import path

from .views import a_students, b_quizzes, c_alerts, d_interventions, e_stats

app_name = 'core'

urlpatterns = [
    # A 学生与班级管理（组长）
    path('', a_students.index, name='index'),
    path('students/', a_students.student_list, name='student_list'),
    path('students/create/', a_students.student_create, name='student_create'),
    path('students/<int:pk>/edit/', a_students.student_edit, name='student_edit'),
    path('students/<int:pk>/delete/', a_students.student_delete, name='student_delete'),

    # B 测验与成绩录入
    path('quizzes/', b_quizzes.quiz_list, name='quiz_list'),
    path('quizzes/create/', b_quizzes.quiz_create, name='quiz_create'),
    path('quizzes/<int:pk>/scores/', b_quizzes.score_entry, name='score_entry'),
    path('scores/<int:pk>/edit/', b_quizzes.score_edit, name='score_edit'),

    # C 预警筛选
    path('alerts/', c_alerts.alert_list, name='alert_list'),
    path('alerts/assign/', c_alerts.alert_assign, name='alert_assign'),

    # D 干预任务与执行记录
    path('interventions/', d_interventions.intervention_list, name='intervention_list'),
    path('interventions/create/', d_interventions.intervention_create, name='intervention_create'),
    path('interventions/<int:pk>/', d_interventions.intervention_detail, name='intervention_detail'),
    path('records/<int:pk>/status/', d_interventions.record_status, name='record_status'),

    # E 效果评价统计
    path('interventions/<int:pk>/report/', e_stats.intervention_report, name='intervention_report'),
    path('stats/', e_stats.stats_overview, name='stats_overview'),
]
