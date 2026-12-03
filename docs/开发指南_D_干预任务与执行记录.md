# 选题21 开发指南 · D 模块：干预任务与执行记录

> **用法**（二选一）：
> - **有 AI agent**（Claude Code、Codex、Cursor、Trae、通义灵码、豆包（开「工作模式」）、Kimi Agent、DeepSeek Harness 等能直接改项目文件的）：clone 仓库后对它说「读一下 AGENTS.md，我负责这个模块，按流程做完并开 PR」。它会自己读这份指南。
> - **只有网页聊天 AI**：把这整份文档原样发给它，再说「请按这份指南，给出本模块所有文件的完整代码，每个文件单独一个代码块并写明路径」，然后按「第 7 节 交付步骤」放进项目、自测、提交。

---

## 给 AI 助手的说明

你是我的 Django 编程助手。我在做一个 5 人小组的 Web 课程项目，我负责其中的 **D 模块：干预任务与执行记录**。
项目骨架、数据模型、路由、公共模板都已经由组长写好，**不能修改**。请你只写下面「我需要的文件」里列出的文件，严格按本文档的模型字段、视图函数名、URL 名称、模板路径来写，不要自己改名字、不要新增模型、不要修改 models.py / urls.py / base.html / settings.py。

**我需要的文件（全部给完整代码）：**
- `core/views/d_interventions.py`（整个文件替换，删掉里面原来的 placeholder）
- `core/forms/d_interventions.py`
- `core/templates/core/d/` 下用到的所有模板
- `core/tests/test_d.py`

---

## 1. 项目概况

- 项目：教学干预与学习效果评价系统。教师录入测验成绩 → 筛出低分预警学生 → 创建干预任务（补充练习/辅导）→ 跟踪执行状态 → 对比干预前后成绩。
- 技术：Python 3.10+、Django 5.2、SQLite。不使用前端框架和图表库，不需要登录。
- 一个 Django 项目 `teachsys`，一个 App `core`，URL 命名空间是 `core`。
- 五个模块：A 学生管理（组长，已完成）、B 测验与成绩、C 预警筛选、D 干预任务、E 效果统计。

目录（只列相关部分）：
```
teachsys/settings.py, urls.py        # 组长维护
core/models.py                       # 组长维护，见第 2 节
core/urls.py                         # 组长维护，路由已全部注册
core/views/d_interventions.py             # ← 我写
core/forms/d_interventions.py             # ← 我写
core/templates/core/base.html        # 公共布局，见第 4 节
core/templates/core/d/                 # ← 我的模板放这里
core/tests/test_d.py                   # ← 我写
core/static/core/style.css           # 公共样式
```

## 2. 数据模型（`core/models.py`，只读）

```python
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
```

## 3. 我负责的路由（已在 `core/urls.py` 注册好，函数名必须一致）

```python
    path('interventions/', d_interventions.intervention_list, name='intervention_list'),
    path('interventions/create/', d_interventions.intervention_create, name='intervention_create'),
    path('interventions/<int:pk>/', d_interventions.intervention_detail, name='intervention_detail'),
    path('records/<int:pk>/status/', d_interventions.record_status, name='record_status'),
```

模板里链接一律用 `{% url 'core:名字' %}` 或 `{% url 'core:名字' 对象.pk %}`；视图里重定向用 `redirect('core:名字', pk=...)`。
其他模块的 URL 名字（可以链接过去）：`index`、`student_list`、`quiz_list`、`score_entry`、`alert_list`、`intervention_list`、`intervention_create`、`intervention_detail`、`intervention_report`、`stats_overview`。

## 4. 我的模块要做什么

### 要实现的 4 个视图

1. `intervention_list(request)` —— GET /interventions/
   - 列出全部干预任务：名称、类型、前测、后测、对象人数、已完成人数、创建时间。人数用 `annotate(total=Count('records'), done=Count('records', filter=Q(records__status='done')))`。
   - 支持 `?type=practice|tutoring` 筛选。每行链接到详情；页面上有「新建干预」按钮 → `core:intervention_create`。
   - 模板：`core/d/intervention_list.html`
2. `intervention_create(request)` —— GET/POST /interventions/create/
   - `InterventionForm`（ModelForm，字段 title、type、pre_quiz、post_quiz、note）。前测必填（模型里本来就必填），后测可空。
   - 在表单 `clean()` 里校验：后测不能和前测是同一个测验。
   - 成功后重定向到新任务的 `core:intervention_detail`。模板：`core/d/intervention_form.html`
3. `intervention_detail(request, pk)` —— GET /interventions/<pk>/
   - 显示任务信息，以及链接「查看效果报告」→ `core:intervention_report`（E 模块做的）、「从预警名单添加学生」→ `core:alert_list`（C 模块做的）。
   - 表格列出该任务的所有 `records`（`select_related('student')`）：学号、姓名、状态、反馈。
   - 状态不是「已完成/已取消」的行，最后一列放一个小的 **POST** 表单，提交到 `core:record_status`：一个状态下拉框 + 反馈输入框 + 「更新」按钮。已结束的行只显示文字。
   - 模板：`core/d/intervention_detail.html`
4. `record_status(request, pk)` —— 只接受 POST（`@require_POST`）/records/<pk>/status/（pk 是 InterventionRecord 的 id）
   - 用 `RecordStatusForm`（ModelForm，字段 status、feedback）。
   - 如果记录当前状态在 `InterventionRecord.FINAL` 里（已完成或已取消）→ `messages.error('已结束的记录不能再修改')`，不保存。
   - 否则表单合法就保存，`messages.success`。最后都重定向回所属任务的 `core:intervention_detail`。

### 表单文件 `core/forms/d_interventions.py`
`InterventionForm`、`RecordStatusForm`。

### 测试 `core/tests/test_d.py`（2 条）
- T07：新建干预任务不选前测 → 返回 200 且数据库没有新增任务。
- T08：对状态为 done 的记录 POST 改成 doing → 状态仍是 done。

## 5. 公共约定（必须遵守）

- 修改数据只用 POST，表单里写 `{% csrf_token %}`，成功后 `redirect(...)`，不要在 POST 成功后直接 render。
- 表单流程：GET 显示空表单 → POST 绑定数据 → `is_valid()` → 合法保存并重定向；不合法带错误信息重新渲染。
- 提示信息用 `from django.contrib import messages`，`messages.success(request, '...')` / `messages.error(...)`。base.html 已经统一显示，不用自己写。
- 每个模板第一行 `{% extends 'core/base.html' %}`，内容写在 `{% block content %}...{% endblock %}` 里，标题用 `<h1>`。
- 可直接用的 CSS 类（style.css 已有）：`table`（普通表格就有样式）、`.bar`（一行筛选条）、`.btn`（链接做成按钮）、`button`（自动是按钮样式）、`button.link`（像链接的按钮，适合行内删除）、`.ops`（表格里一行操作按钮）、`.form`（竖排表单）、`.cards` / `.card`（统计卡片，`<b>` 里放大数字）。需要别的样式就在模板里写 `<style>`，不要改 style.css。
- 查列表时用 `select_related` 避免 N+1 查询。
- 只用合成数据，不要放真实学生信息。

base.html 全文（供参考，不要改）：
```html
{% load static %}<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{% block title %}教学干预与学习效果评价系统{% endblock %}</title>
  <link rel="stylesheet" href="{% static 'core/style.css' %}">
</head>
<body>
<header class="nav">
  <a class="brand" href="{% url 'core:index' %}">教学干预评价</a>
  <a href="{% url 'core:student_list' %}">学生</a>
  <a href="{% url 'core:quiz_list' %}">测验与成绩</a>
  <a href="{% url 'core:alert_list' %}">预警</a>
  <a href="{% url 'core:intervention_list' %}">干预任务</a>
  <a href="{% url 'core:stats_overview' %}">统计</a>
</header>
<main>
  {% for m in messages %}<p class="msg {{ m.tags }}">{{ m }}</p>{% endfor %}
  {% block content %}{% endblock %}
</main>
<footer>Web应用开发综合项目 · 选题21 · 仅使用合成数据</footer>
</body>
</html>
```

## 6. 参考样例：A 模块（组长写的，照这个风格写）

`core/views/a_students.py`：
```python
"""A 学生与班级管理（负责人：组长）。也是其他模块写视图的参考样例。"""
from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from ..forms.a_students import StudentForm
from ..models import Intervention, Quiz, Student


def index(request):
    return render(request, 'core/a/index.html', {
        'student_count': Student.objects.count(),
        'quiz_count': Quiz.objects.count(),
        'intervention_count': Intervention.objects.count(),
    })


def student_list(request):
    q = request.GET.get('q', '').strip()
    class_name = request.GET.get('class_name', '')
    students = Student.objects.all()
    if q:
        students = students.filter(Q(name__contains=q) | Q(student_no__contains=q))
    if class_name:
        students = students.filter(class_name=class_name)
    classes = Student.objects.values_list('class_name', flat=True).distinct().order_by('class_name')
    return render(request, 'core/a/student_list.html', {
        'students': students, 'q': q, 'class_name': class_name, 'classes': classes,
    })


def student_create(request):
    form = StudentForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, '学生已添加')
        return redirect('core:student_list')
    return render(request, 'core/a/student_form.html', {'form': form, 'title': '新增学生'})


def student_edit(request, pk):
    student = get_object_or_404(Student, pk=pk)
    form = StudentForm(request.POST or None, instance=student)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, '学生信息已更新')
        return redirect('core:student_list')
    return render(request, 'core/a/student_form.html', {'form': form, 'title': '编辑学生'})


@require_POST
def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    student.delete()
    messages.success(request, f'已删除 {student.name}')
    return redirect('core:student_list')
```

`core/templates/core/a/student_list.html`：
```html
{% extends 'core/base.html' %}
{% block content %}
<h1>学生管理</h1>
<form method="get" class="bar">
  <input name="q" value="{{ q }}" placeholder="学号或姓名">
  <select name="class_name">
    <option value="">全部班级</option>
    {% for c in classes %}<option value="{{ c }}" {% if c == class_name %}selected{% endif %}>{{ c }}</option>{% endfor %}
  </select>
  <button>搜索</button>
  <a class="btn" href="{% url 'core:student_create' %}">新增学生</a>
</form>
<table>
  <tr><th>学号</th><th>姓名</th><th>班级</th><th>操作</th></tr>
  {% for s in students %}
  <tr>
    <td>{{ s.student_no }}</td><td>{{ s.name }}</td><td>{{ s.class_name }}</td>
    <td class="ops">
      <a href="{% url 'core:student_edit' s.pk %}">编辑</a>
      <form method="post" action="{% url 'core:student_delete' s.pk %}">{% csrf_token %}<button class="link">删除</button></form>
    </td>
  </tr>
  {% empty %}
  <tr><td colspan="4">没有符合条件的学生</td></tr>
  {% endfor %}
</table>
{% endblock %}
```

`core/templates/core/a/student_form.html`：
```html
{% extends 'core/base.html' %}
{% block content %}
<h1>{{ title }}</h1>
<form method="post" class="form">
  {% csrf_token %}
  {{ form.as_p }}
  <button>保存</button>
  <a href="{% url 'core:student_list' %}">返回</a>
</form>
{% endblock %}
```

测试写法参考（`core/tests/test_a.py` 的风格）：用 `django.test.TestCase`，在 `setUp` 里造数据，用 `self.client.get/post(reverse('core:...'), {...})`，用 `assertContains` / `assertEqual` 断言。测试方法名带编号，如 `test_t03_xxx`。

---

## 7. 交付步骤（这一节是给我自己看的）

1. **准备环境**（第一次）：装好 Python 3.10+ 和 Git。把 GitHub 用户名发给组长，组长拉你进仓库 `qinpei-dev/teachsys-21`，到邮箱或 GitHub 通知里接受邀请。
2. **拉代码、建分支**：
   ```bash
   git clone https://github.com/qinpei-dev/teachsys-21.git
   cd teachsys-21
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   python manage.py migrate
   python manage.py loaddata demo
   git checkout -b feat/d-interventions
   ```
3. **放代码**：用 agent 的话它会直接改好；用聊天 AI 就把它给的代码粘到对应文件里（只动开头「我需要的文件」里列的那几个）。
4. **自测**：
   - `python manage.py runserver`，浏览器打开 http://127.0.0.1:8000/ ，点导航栏进你的页面，把每个功能都点一遍。
   - `python manage.py test core`，全部 OK 才算过。报错就把**完整报错信息**发给 AI 让它改。
5. **写个人说明**：复制 `docs/个人说明/模板.md` 为 `docs/个人说明/<字母>_<姓名>.md`，写清自己做了啥、测试、截图，组长用它汇总报告。然后**提交**：
   ```bash
   git add core/views/d_interventions.py core/forms/d_interventions.py core/templates/core/d/ core/tests/test_d.py docs/个人说明/
   git commit -m "D: 干预任务与执行记录"
   git push -u origin feat/d-interventions
   ```
   然后在 GitHub 仓库页面点 **Compare & pull request** 开 PR，在群里告诉组长。
6. **不会用 Git？** 把这几个文件直接打包发给组长也行。
7. **答辩准备**：你要能讲清楚自己模块的每个视图在做什么、用了哪些 ORM 查询、表单怎么校验，测试用例 T07、T08 是你的。不懂的地方让 AI 逐行解释。
