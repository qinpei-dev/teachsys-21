from django.db import models


class Student(models.Model):
    student_no = models.CharField('学号', max_length=20, unique=True)
    name = models.CharField('姓名', max_length=50)
    class_name = models.CharField('班级', max_length=50)

    class Meta:
        ordering = ['student_no']

    def __str__(self):
        return f'{self.student_no} {self.name}'


class Quiz(models.Model):
    PHASES = [('pre', '前测'), ('post', '后测'), ('normal', '平时')]
    title = models.CharField('测验名称', max_length=100)
    course = models.CharField('课程', max_length=100)
    phase = models.CharField('阶段', max_length=10, choices=PHASES, default='normal')
    date = models.DateField('日期')
    full_score = models.PositiveIntegerField('满分', default=100)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return f'{self.title}（{self.get_phase_display()}）'


class Score(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='scores', verbose_name='学生')
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='scores', verbose_name='测验')
    value = models.DecimalField('得分', max_digits=5, decimal_places=1)

    class Meta:
        unique_together = ('student', 'quiz')

    def __str__(self):
        return f'{self.student.name} {self.quiz.title} {self.value}'


class Intervention(models.Model):
    TYPES = [('practice', '补充练习'), ('tutoring', '辅导')]
    title = models.CharField('干预名称', max_length=100)
    type = models.CharField('类型', max_length=10, choices=TYPES)
    pre_quiz = models.ForeignKey(Quiz, on_delete=models.PROTECT, related_name='pre_interventions', verbose_name='前测')
    post_quiz = models.ForeignKey(Quiz, on_delete=models.PROTECT, related_name='post_interventions',
                                  null=True, blank=True, verbose_name='后测')
    note = models.TextField('说明', blank=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class InterventionRecord(models.Model):
    STATUS = [('todo', '待开始'), ('doing', '进行中'), ('done', '已完成'), ('cancelled', '已取消')]
    FINAL = ('done', 'cancelled')
    intervention = models.ForeignKey(Intervention, on_delete=models.CASCADE, related_name='records', verbose_name='干预')
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='records', verbose_name='学生')
    status = models.CharField('状态', max_length=10, choices=STATUS, default='todo')
    feedback = models.TextField('执行反馈', blank=True)

    class Meta:
        unique_together = ('intervention', 'student')

    def __str__(self):
        return f'{self.intervention.title} - {self.student.name}'
