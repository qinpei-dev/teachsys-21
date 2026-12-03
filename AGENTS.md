# 给 AI agent 的说明

这是一个 5 人小组的 Django 课程项目（选题 21：教学干预与学习效果评价系统）。你在帮其中一名组员完成**他自己负责的那一个模块**。组长已经写好了骨架、模型、路由和 A 模块。

## 先弄清楚是哪个模块

问用户负责 B / C / D / E 哪个模块（如果他没说）。对应关系：

| 模块 | Issue | 开发指南 | 分支 |
|---|---|---|---|
| B 测验与成绩录入 | #2 | `docs/开发指南_B_测验与成绩录入.md` | `feat/b-quizzes` |
| C 预警筛选 | #3 | `docs/开发指南_C_预警筛选.md` | `feat/c-alerts` |
| D 干预任务与执行记录 | #4 | `docs/开发指南_D_干预任务与执行记录.md` | `feat/d-interventions` |
| E 效果评价统计 | #5 | `docs/开发指南_E_效果评价统计.md` | `feat/e-stats` |

**完整读一遍对应的开发指南**，它就是需求文档：模型字段、视图函数名、URL 名称、模板路径、要写的测试都在里面。照 A 模块（`core/views/a_students.py`、`core/templates/core/a/`）的风格写。

## 硬性规则

- **只改本模块的 4 处**（外加自己的个人说明）：`core/views/<x>.py`、`core/forms/<x>.py`、`core/templates/core/<x>/`、`core/tests/test_<x>.py`。
- **不改** `core/models.py`、`core/urls.py`、`core/templates/core/base.html`、`core/static/core/style.css`、`teachsys/settings.py`，也不新增迁移。真觉得要改，停下来告诉用户去群里找组长。
- 不加新依赖（`requirements.txt` 只有 Django），不用前端框架和图表库。
- 只用合成数据，不放真实学生信息。

## 流程

1. 认领：如果装了 `gh` 且已登录，`gh issue edit <编号> --add-assignee @me`；否则提醒用户去 Issue 页面右侧点 *assign yourself*。已经被别人领了就停下告诉用户。
2. 环境（第一次）：
   ```bash
   python -m venv .venv
   .venv\Scripts\activate            # macOS/Linux: source .venv/bin/activate
   pip install -r requirements.txt
   python manage.py migrate
   python manage.py loaddata demo
   ```
3. `git checkout main && git pull`，再 `git checkout -b <分支>`。
4. 按开发指南写代码。
5. 自测：`python manage.py test core` 必须全部 OK（包括别人的测试）。再 `python manage.py runserver`，让用户在浏览器里把本模块页面点一遍。
6. 提交并开 PR：
   ```bash
   git add <本模块那 4 处> docs/个人说明/
   git commit -m "<字母>: <模块名>"
   git push -u origin <分支>
   gh pr create --fill --body "Closes #<Issue 编号>"   # 没有 gh 就让用户在 GitHub 页面点 Compare & pull request
   ```
   PR 由组长合并，不要自己合并，不要 push 到 main。
7. 个人说明：复制 `docs/个人说明/模板.md` 为 `docs/个人说明/<字母>_<姓名>.md`，按实际写好，和代码一起在第 6 步提交（组长用它汇总报告）。
8. 最后用通俗的话给用户讲一遍：每个视图做什么、用了哪些 ORM 查询、表单怎么校验、两条测试测了什么。答辩要他自己讲。
