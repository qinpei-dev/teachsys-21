from django.test import TestCase
from django.urls import reverse

from core.models import Student


class StudentTests(TestCase):
    def setUp(self):
        Student.objects.create(student_no='2024001', name='张三', class_name='大数据1班')
        Student.objects.create(student_no='2024002', name='李四', class_name='大数据2班')

    def test_t01_duplicate_student_no(self):
        resp = self.client.post(reverse('core:student_create'),
                                {'student_no': '2024001', 'name': '王五', 'class_name': '大数据1班'})
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(Student.objects.filter(student_no='2024001').count(), 1)

    def test_t02_search_by_name(self):
        resp = self.client.get(reverse('core:student_list'), {'q': '张'})
        self.assertContains(resp, '张三')
        self.assertNotContains(resp, '李四')
