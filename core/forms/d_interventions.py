"""D 干预任务与执行记录 的表单。"""
from django import forms

from ..models import Intervention, InterventionRecord


class InterventionForm(forms.ModelForm):
    """新建干预任务：前测必填，后测可空，但两者不能是同一个测验。"""

    class Meta:
        model = Intervention
        fields = ['title', 'type', 'pre_quiz', 'post_quiz', 'note']
        widgets = {
            'note': forms.Textarea(attrs={'rows': 3}),
        }

    def clean(self):
        cleaned_data = super().clean()
        pre_quiz = cleaned_data.get('pre_quiz')
        post_quiz = cleaned_data.get('post_quiz')
        if pre_quiz and post_quiz and pre_quiz.pk == post_quiz.pk:
            self.add_error('post_quiz', '后测不能和前测是同一个测验')
        return cleaned_data


class RecordStatusForm(forms.ModelForm):
    """更新一条执行记录的状态和反馈。"""

    class Meta:
        model = InterventionRecord
        fields = ['status', 'feedback']
        widgets = {
            'feedback': forms.Textarea(attrs={'rows': 2}),
        }
