# 教学干预与学习效果评价系统（选题 21）

Web应用开发综合项目。分工、模型、路由、测试用例见组内文档《选题21 分工与接口约定》。

**怎么开始**：
1. 到 [Issues](https://github.com/qinpei-dev/teachsys-21/issues) 里挑一个带 `待认领` 的模块，右侧 Assignees 点 *assign yourself*（先到先得，一人一个）。
2. clone 仓库，对你的 AI agent（Claude Code / Codex / Cursor / Trae / 豆包工作模式 / Kimi Agent / DeepSeek Harness 等）说：「读一下 AGENTS.md，我负责 X 模块，按流程做完并开 PR」。
3. 只有网页聊天 AI 的话，把 `docs/开发指南_<模块>.md` 整份发给它，按指南第 7 节操作。
4. 做完后照 `docs/个人说明/模板.md` 写一份自己的说明（做了啥、测试、截图），跟代码一起提交，组长汇总成报告。

## 本地运行

```bash
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py loaddata demo  # 30 名合成学生、3 次测验、1 项干预
python manage.py runserver
```

打开 http://127.0.0.1:8000/

## 分工与文件

| 模块 | 负责人 | 视图 | 表单 | 模板目录 | 测试 |
|---|---|---|---|---|---|
| A 学生与班级管理 + 骨架 | 李勤培（组长） | core/views/a_students.py | core/forms/a_students.py | core/templates/core/a/ | core/tests/test_a.py |
| B 测验与成绩录入 | 见 Issue | core/views/b_quizzes.py | core/forms/b_quizzes.py | core/templates/core/b/ | core/tests/test_b.py |
| C 预警筛选 | 见 Issue | core/views/c_alerts.py | core/forms/c_alerts.py | core/templates/core/c/ | core/tests/test_c.py |
| D 干预任务与执行记录 | 见 Issue | core/views/d_interventions.py | core/forms/d_interventions.py | core/templates/core/d/ | core/tests/test_d.py |
| E 效果评价统计 | 见 Issue | core/views/e_stats.py | core/forms/e_stats.py | core/templates/core/e/ | core/tests/test_e.py |

- B–E 的视图目前只显示“待实现”，路由已全部注册在 `core/urls.py`，认领后直接改自己的文件即可，写法参考 A 模块。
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
