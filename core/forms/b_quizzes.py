from django import forms
from ..models import Quiz, Score

class QuizForm(forms.ModelForm):
    class Meta:
        model = Quiz
        fields = ['title', 'course', 'phase', 'date', 'full_score']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
        }

class ScoreForm(forms.ModelForm):
    class Meta:
        model = Score
        fields = ['value']

    def clean_value(self):
        value = self.cleaned_data.get('value')
        # 获取该成绩对应的测验满分
        if self.instance and self.instance.pk:
            full_score = self.instance.quiz.full_score
            if value is not None and (value < 0 or value > full_score):
                raise forms.ValidationError(f'得分必须在 0 到 {full_score} 之间。')
        return value