# D 模块：干预任务与执行记录 —— 朱乙鑫

## 1. 我做了什么

- 干预任务列表 `/interventions/`：显示每个任务的名称、类型、前测、后测、对象人数、已完成人数和创建时间；支持按「补充练习 / 辅导」筛选，并提供「新建干预」入口。
- 新建干预任务 `/interventions/create/`：填写名称、类型、前测、后测和说明；前测必填、后测可空，并校验后测不能和前测是同一个测验。
- 任务详情 `/interventions/<pk>/`：显示任务信息和执行记录表（学号、姓名、状态、反馈）；提供「查看效果报告」和「从预警名单添加学生」两个跨模块入口。
- 更新执行记录 `/records/<pk>/status/`：未结束的记录可以在详情页表格里直接改状态、填反馈并提交；已完成或已取消的记录会被锁定，不允许再改。

## 2. 关键实现

- `intervention_list`：用 `annotate(total=Count('records'), done=Count('records', filter=Q(records__status='done')))` 一条查询同时算出对象人数和已完成人数；用 `select_related('pre_quiz', 'post_quiz')` 避免列表页 N+1；`?type=practice|tutoring` 只接受模型里定义的类型，其他值按全部处理。
- `intervention_create`：`InterventionForm` 是 ModelForm，字段为 `title/type/pre_quiz/post_quiz/note`。`clean()` 取出 `pre_quiz` 和 `post_quiz`，两者都存在且 `pk` 相同时用 `add_error('post_quiz', ...)` 拒绝提交；保存成功后 `redirect` 到新任务详情，不直接 render。
- `intervention_detail`：用 `get_object_or_404` 取任务，记录用 `select_related('student').order_by('student__student_no')` 一次查出；遍历时给每条记录标记 `is_final`，未结束的记录才绑定一个 `RecordStatusForm(instance=record, auto_id=False)`，这样同一页多行表单不会产生重复的 `id`。
- `record_status`：用 `@require_POST` 限制为 POST。先判断当前状态是否在 `InterventionRecord.FINAL`（`done`/`cancelled`）里，是则 `messages.error('已结束的记录不能再修改')` 并直接重定向，不绑定、不保存；否则用 `RecordStatusForm` 校验并保存，`messages.success` 后重定向回详情页。
- 所有修改数据的操作都使用 POST + `{% csrf_token %}`，提示信息交给 `base.html` 统一显示；查询列表和记录时都用了 `select_related`。

## 3. 测试

- T07：新建干预任务不选前测，POST 后返回 200，且数据库里的任务数量不变，说明 ModelForm 的必填校验生效。
- T08：对状态为 `done` 的记录 POST 把状态改成 `doing`，最终状态仍是 `done`，反馈也没有被写入，说明已结束记录被锁定。
- 运行 `python manage.py test core`，A、C、D 三个模块共 6 条测试全部 OK。

## 4. 运行截图

![干预任务列表](img/干预任务列表.png)
![新建干预任务](img/新建干预任务.png)
![干预任务详情](img/干预任务详情.png)

## 5. 遇到的问题和解决

- 问题：列表页同时统计「对象人数」和「已完成人数」，担心两个 `Count` 关联同一批记录会把数字算大。
  解决：两个聚合都基于 `records` 这同一个关联，对 `records` 只有一次 JOIN，实际页面上 8 条记录、7 条已完成，数字正确；没有再加 `distinct`。
- 问题：详情页每一行都要放一个状态下拉框和反馈框，多个 `ModelForm` 会生成重复的 `id_status`、`id_feedback`，HTML 不合法。
  解决：绑定时加 `auto_id=False`，保留字段名 `status`、`feedback` 供后端校验，但不输出重复 `id`。
- 问题：已完成的记录仍然提交表单时，不能只靠前端隐藏，必须在后端拦住。
  解决：`record_status` 在绑定表单之前先检查 `record.status in InterventionRecord.FINAL`，命中就直接报错重定向。
- 问题：列表和详情默认会为每条记录、每个测验重复查库。
  解决：列表用 `select_related('pre_quiz', 'post_quiz')`，详情用 `select_related('student')`，减少查询次数。
