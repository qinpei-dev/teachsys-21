from django.test import TestCase
from django.urls import reverse
from datetime import date
from ..models import Quiz, Student, Score

class BModuleTest(TestCase):
    def setUp(self):
        self.student = Student.objects.create(student_no='001', name='张三', class_name='一班')
        self.quiz = Quiz.objects.create(title='前测', course='数学', phase='pre', date=date.today(), full_score=100)
        self.score_entry_url = reverse('core:score_entry', args=[self.quiz.pk])

    def test_t03_score_exceeds_full_score(self):
        """T03: 录入超过满分的成绩 → 页面提示错误，数据库里没有这条成绩。"""
        response = self.client.post(self.score_entry_url, {
            f'score_{self.student.id}': '105'
        })
        self.assertContains(response, '得分必须在 0 到 100 之间')
        self.assertEqual(Score.objects.count(), 0)

    def test_t04_duplicate_entry_updates_value(self):
        """T04: 同一学生同一测验录两次 → 数据库里只有一条，分数是第二次的值。"""
        self.client.post(self.score_entry_url, {f'score_{self.student.id}': '80'})
        self.assertEqual(Score.objects.count(), 1)
        
        self.client.post(self.score_entry_url, {f'score_{self.student.id}': '90'})
        self.assertEqual(Score.objects.count(), 1)
        self.assertEqual(Score.objects.first().value, 90.0)