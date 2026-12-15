# A 模块：学生与班级管理 + 项目骨架 —— 李勤培（组长）

## 1. 我做了什么
- 项目骨架：建立 Django 项目 `teachsys` 和 App `core`，配置 SQLite、模板、静态文件；写好 5 个模型（Student、Quiz、Score、Intervention、InterventionRecord）和迁移；在 `core/urls.py` 一次注册全部 17 条命名路由（B–E 先指向“待实现”页面，保证整站随时能跑）。
- 公共模板：`base.html`（顶部导航、消息提示、页脚）和 `style.css`（表格、按钮、筛选条、统计卡片），其他模块的模板都继承它。
- 演示数据：`core/fixtures/demo.json`，30 名合成学生、3 次测验（前测/后测/平时）、90 条成绩、1 项干预和 8 条执行记录，`loaddata demo` 一条命令就能演示完整流程。
- A 模块页面：首页（学生数/测验数/干预数概览）、学生列表（按学号或姓名搜索、按班级筛选）、新增学生、编辑学生、删除学生。
- 组织协作：在 GitHub 私有仓库建 Issue 让组员认领模块，为 B–E 各写一份开发指南（模型、路由、模板路径、测试要求）；配置 GitHub Actions，每个 PR 自动跑 `python manage.py test core`；审查并合并组员的 PR。

## 2. 关键实现
- 视图（`core/views/a_students.py`）：
  - `index`：用 `count()` 统计三类数据，渲染首页卡片。
  - `student_list`：读取 `q` 和 `class_name` 两个 GET 参数；`Q(name__contains=q) | Q(student_no__contains=q)` 实现学号或姓名的模糊搜索；班级下拉框用 `values_list('class_name', flat=True).distinct()` 动态生成。
  - `student_create` / `student_edit`：同一个 `StudentForm`，GET 显示表单，POST 绑定数据后 `is_valid()`，合法则保存、`messages.success` 提示并 `redirect` 回列表，不合法带错误重新渲染。
  - `student_delete`：`@require_POST`，只接受 POST，防止通过链接误删。
- ORM 与模型约束：`Student.student_no` 设 `unique=True`；`Score` 设 `unique_together=('student','quiz')` 保证同一学生同一测验只有一条成绩；`InterventionRecord` 设 `unique_together=('intervention','student')` 防止重复加入干预；`Intervention.pre_quiz/post_quiz` 用 `on_delete=PROTECT`，被干预引用的测验不能被删。
- 表单校验：`StudentForm` 是 ModelForm，学号唯一、字段必填和长度由模型约束自动校验。
- 全站约定：修改数据只用 POST + `{% csrf_token %}`，成功后重定向；提示信息统一由 `base.html` 显示。

## 3. 测试
- T01：新增一个学号已存在的学生 → 返回 200 并显示错误，数据库中该学号仍只有 1 条。结果 OK。
- T02：按姓名关键字“张”搜索 → 结果包含“张三”，不包含“李四”。结果 OK。
- 全部模块合并后运行 `python manage.py test core`，T01–T10 共 10 条测试全部 OK。

## 4. 运行截图
![首页](img/A_首页.png)
![学生列表](img/A_学生列表.png)
![新增学生](img/A_新增学生.png)
![学号重复校验](img/A_学号重复校验.png)

## 5. 遇到的问题和解决
- 问题：五个人并行开发，如果各自改模型、路由和公共模板，合并时会大量冲突。
  解决：模型、路由、`base.html` 由组长一次写好并锁定，B–E 的路由先挂“待实现”页面；每人只改自己模块的 views / forms / templates / tests 四处，合并基本没有冲突。
- 问题：组员 Git 和 Django 基础不一，有人只能用网页版 AI。
  解决：为每个模块写一份自包含的开发指南（可以直接整份发给 AI），并在 README 和 AGENTS.md 里写清提交流程；不会用 Git 的组员可以直接把文件发给组长，由组长代为提交（E 模块即如此）。
- 问题：组员提交的代码质量难以逐行把关。
  解决：配置 GitHub Actions，每个 PR 自动跑全部测试，测试不过不合并；合并前再人工审查，E 模块审查时发现并修正了 0 分显示成“—”、最高/最低分小数位过长等显示问题。
