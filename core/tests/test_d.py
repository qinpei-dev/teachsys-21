from django.test import TestCase
from django.urls import reverse

from core.models import Intervention, InterventionRecord, Quiz, Student


class DInterventionTests(TestCase):
    def setUp(self):
        self.student = Student.objects.create(
            student_no='S001', name='张三', class_name='大数据1班',
        )
        self.pre_quiz = Quiz.objects.create(
            title='干预前测', course='Python', phase='pre', date='2026-01-05',
        )
        self.post_quiz = Quiz.objects.create(
            title='干预后测', course='Python', phase='post', date='2026-02-05',
        )
        self.intervention = Intervention.objects.create(
            title='ORM 补充练习', type='practice',
            pre_quiz=self.pre_quiz, post_quiz=self.post_quiz,
        )
        self.record = InterventionRecord.objects.create(
            intervention=self.intervention, student=self.student, status='done',
        )

    def test_t07_create_without_pre_quiz(self):
        """T07：新建干预任务不选前测 → 返回 200，且不新增任务。"""
        before = Intervention.objects.count()
        response = self.client.post(reverse('core:intervention_create'), {
            'title': '缺少前测的任务',
            'type': 'practice',
            'pre_quiz': '',
            'post_quiz': self.post_quiz.pk,
            'note': '',
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Intervention.objects.count(), before)

    def test_t08_final_record_cannot_change(self):
        """T08：对已完成（done）的记录提交 doing → 状态仍是 done。"""
        response = self.client.post(
            reverse('core:record_status', args=[self.record.pk]),
            {'status': 'doing', 'feedback': '尝试改回进行中'},
        )
        self.assertRedirects(
            response,
            reverse('core:intervention_detail', args=[self.intervention.pk]),
        )
        self.record.refresh_from_db()
        self.assertEqual(self.record.status, 'done')
        self.assertEqual(self.record.feedback, '')
