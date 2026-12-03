from django.test import TestCase
from django.urls import reverse
from core.models import Student, Quiz, Score, Intervention, InterventionRecord


class CAlertTestCase(TestCase):
    def setUp(self):
        # 创建学生
        self.s1 = Student.objects.create(student_no="S001", name="张三", class_name="1班")
        self.s2 = Student.objects.create(student_no="S002", name="李四", class_name="1班")
        self.s3 = Student.objects.create(student_no="S003", name="王五", class_name="1班")
        # 创建测验
        self.quiz1 = Quiz.objects.create(title="单元测验1", course="Python", phase="normal", date="2026-01-01", full_score=100)
        # 成绩：50，70，55；阈值60，则s1、s3预警
        Score.objects.create(student=self.s1, quiz=self.quiz1, value=50.0)
        Score.objects.create(student=self.s2, quiz=self.quiz1, value=70.0)
        Score.objects.create(student=self.s3, quiz=self.quiz1, value=55.0)
        # 创建干预任务
        self.interv1 = Intervention.objects.create(
            title="基础补练",
            type="practice",
            pre_quiz=self.quiz1
        )

    def test_t05_filter_below_threshold(self):
        """T05：分数线60筛选某测验 → 页面只包含低于60分的学生"""
        url = reverse("core:alert_list")
        resp = self.client.get(url, {"quiz": self.quiz1.pk, "threshold": 60})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "张三")
        self.assertContains(resp, "王五")
        self.assertNotContains(resp, "李四")

    def test_t06_assign_same_student_twice(self):
        """T06：同一学生两次加入同一干预任务 → InterventionRecord只有一条"""
        assign_url = reverse("core:alert_assign")
        post_data = {
            "student_ids": [self.s1.pk],
            "intervention": self.interv1.pk
        }
        # 第一次提交
        self.client.post(assign_url, post_data)
        # 第二次提交同一个学生
        self.client.post(assign_url, post_data)

        records = InterventionRecord.objects.filter(intervention=self.interv1, student=self.s1)
        self.assertEqual(records.count(), 1)