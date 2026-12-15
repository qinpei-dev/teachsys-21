# 教学干预与学习效果评价系统（选题 21）

Web应用开发综合项目。分工、模型、路由、测试用例见组内文档《选题21 分工与接口约定》。

**状态**：A–E 五个模块已全部完成并合并，10 条测试全部通过（2026-12-16）。

主要页面：首页 `/`、学生 `/students/`、测验与成绩 `/quizzes/`、预警 `/alerts/`、干预任务 `/interventions/`、效果报告 `/interventions/<pk>/report/`、统计 `/stats/`。

演示流程：预警页选“第四章前测”、分数线 60 → 勾选学生加入“ORM 查询补充练习” → 任务详情里更新执行状态 → 查看效果报告。

## 本地运行

```bash
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py loaddata demo  # 30 名合成学生、3 次测验、90 条成绩、1 项干预
python manage.py runserver
```

打开 http://127.0.0.1:8000/

## 分工与文件

| 模块 | 负责人 | 视图 | 表单 | 模板目录 | 测试 |
|---|---|---|---|---|---|
| A 学生与班级管理 + 骨架 | 李勤培（组长） | core/views/a_students.py | core/forms/a_students.py | core/templates/core/a/ | core/tests/test_a.py |
| B 测验与成绩录入 | 罗阳 | core/views/b_quizzes.py | core/forms/b_quizzes.py | core/templates/core/b/ | core/tests/test_b.py |
| C 预警筛选 | 刘伊言 | core/views/c_alerts.py | core/forms/c_alerts.py | core/templates/core/c/ | core/tests/test_c.py |
| D 干预任务与执行记录 | 朱乙鑫 | core/views/d_interventions.py | core/forms/d_interventions.py | core/templates/core/d/ | core/tests/test_d.py |
| E 效果评价统计 | 郭佳宁 | core/views/e_stats.py | core/forms/e_stats.py | core/templates/core/e/ | core/tests/test_e.py |

- 每人的实现说明和截图见 `docs/个人说明/`。
- 公共文件（`core/models.py`、`core/urls.py`、`core/templates/core/base.html`、`teachsys/settings.py`）由组长维护，要改先在群里说。
- 修改数据只用 POST + `{% csrf_token %}`，成功后 redirect。

## 协作流程

```bash
git checkout -b feat/b-quizzes     # 按模块字母命名
git add core/views/b_quizzes.py core/forms/b_quizzes.py core/templates/core/b/ core/tests/test_b.py
git commit -m "B: 测验列表和成绩录入"
git push -u origin feat/b-quizzes  # 在 GitHub 上开 PR，组长合并
```

运行测试：`python manage.py test core`
