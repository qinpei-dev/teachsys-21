"""E 模块测试。"""
from datetime import date
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from ..models import Intervention, InterventionRecord, Quiz, Score, Student


class EStatsTests(TestCase):

    def setUp(self):
        # 创建学生
        self.s1 = Student.objects.create(student_no='2024001', name='张三', class_name='计科1班')
        self.s2 = Student.objects.create(student_no='2024002', name='李四', class_name='计科1班')
        self.s3 = Student.objects.create(student_no='2024003', name='王五', class_name='计科1班')

        # 创建前测、后测
        self.pre_quiz = Quiz.objects.create(
            title='第1次前测', course='数据结构', phase='pre',
            date=date(2024, 9, 10), full_score=100,
        )
        self.post_quiz = Quiz.objects.create(
            title='第1次后测', course='数据结构', phase='post',
            date=date(2024, 11, 10), full_score=100,
        )

        # 创建干预任务
        self.intervention = Intervention.objects.create(
            title='补充练习干预', type='practice',
            pre_quiz=self.pre_quiz, post_quiz=self.post_quiz,
            note='针对低分学生的补充练习',
        )

        # 把 s1、s2 加入干预
        InterventionRecord.objects.create(intervention=self.intervention, student=self.s1, status='done')
        InterventionRecord.objects.create(intervention=self.intervention, student=self.s2, status='done')

    def test_t09_intervention_report_avg_scores(self):
        """T09：2 个学生的前后测成绩并加入干预 → 报告页包含正确的前测平均分和后测平均分。"""
        # s1: 前测 60，后测 80
        Score.objects.create(student=self.s1, quiz=self.pre_quiz, value=Decimal('60.0'))
        Score.objects.create(student=self.s1, quiz=self.post_quiz, value=Decimal('80.0'))
        # s2: 前测 50，后测 70
        Score.objects.create(student=self.s2, quiz=self.pre_quiz, value=Decimal('50.0'))
        Score.objects.create(student=self.s2, quiz=self.post_quiz, value=Decimal('70.0'))

        url = reverse('core:intervention_report', args=[self.intervention.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

        # 前测平均分：(60 + 50) / 2 = 55.0
        self.assertContains(response, '55.0')
        # 后测平均分：(80 + 70) / 2 = 75.0
        self.assertContains(response, '75.0')
        # 平均提升：20.0
        self.assertContains(response, '+20.0')

    def test_t10_missing_post_score_not_counted(self):
        """T10：一个学生缺后测成绩 → 不计入对比，页面显示缺成绩人数。"""
        # s1: 前后测都有
        Score.objects.create(student=self.s1, quiz=self.pre_quiz, value=Decimal('65.0'))
        Score.objects.create(student=self.s1, quiz=self.post_quiz, value=Decimal('85.0'))
        # s2: 只有前测，缺后测
        Score.objects.create(student=self.s2, quiz=self.pre_quiz, value=Decimal('55.0'))

        url = reverse('core:intervention_report', args=[self.intervention.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

        # 缺后测人数：1 人
        self.assertContains(response, '1 人缺后测成绩')
        # 对比人数：1（只有 s1）
        self.assertContains(response, '对比人数')
        # 前测平均分应该是 s1 的 65.0（s2 缺后测不计入）
        self.assertContains(response, '65.0')
        # 后测平均分应该是 s1 的 85.0
        self.assertContains(response, '85.0')
