"""C 预警筛选 的表单写在这里。"""
from django import forms  # noqa: F401
from core.models import Quiz


class AlertForm(forms.Form):
    quiz = forms.ModelChoiceField(
        queryset=Quiz.objects.all(),
        label="测验"
    )
    threshold = forms.IntegerField(
        label="分数线",
        min_value=0,
        max_value=100,
        initial=60
    )