"""任务接口：列表（含筛选）、新建、编辑、删除、状态流转、看板。

作者：贺欢 2024214353
"""
from datetime import date

from flask import Blueprint, current_app, g, jsonify, request

from ..extensions import db
from ..models import (
    PRIORITY_ORDER,
    Project,
    STATUS_LABELS,
    STATUS_ORDER,
    Task,
    User,
)
from ..security import forbidden, login_required, manager_required
from ..serializers import task_to_dict
from ..services import task_service

bp = Blueprint("tasks", __name__, url_prefix="/api")


def _parse_due_date(raw):
    """"2026-12-24" → date；空串/None → None；格式不对抛 ValueError。"""
    if raw in (None, ""):
        return None
    return date.fromisoformat(str(raw)[:10])


def _read_task_form(data: dict):
    """校验任务表单，返回 (字段字典, 错误列表)。"""
    errors = []
    title = (data.get("title") or "").strip()
    if not title:
        errors.append("任务标题不能为空")
    elif len(title) > 120:
        errors.append("任务标题不能超过 120 个字符")

    priority = data.get("priority") or "medium"
    if priority not in PRIORITY_ORDER:
        errors.append("优先级只能是低/中/高")

    assignee_id = data.get("assignee_id")
    if assignee_id in ("", None):
        assignee_id = None
    else:
        try:
            assignee_id = int(assignee_id)
        except (TypeError, ValueError):
            errors.append("负责人参数不合法")
            assignee_id = None
        else:
            if db.session.get(User, assignee_id) is None:
                errors.append("指定的负责人不存在")

    try:
        due_date = _parse_due_date(data.get("due_date"))
    except ValueError:
        errors.append("截止日期格式应为 YYYY-MM-DD")
        due_date = None

    return {
        "title": title,
        "description": (data.get("description") or "").strip(),
        "priority": priority,
        "assignee_id": assignee_id,
        "due_date": due_date,
    }, errors


@bp.get("/projects/<int:project_id>/tasks")
def list_tasks(project_id: int):
    if db.session.get(Project, project_id) is None:
        return jsonify(error="项目不存在"), 404

    query = Task.query.filter_by(project_id=project_id)
    status = request.args.get("status")
    if status:
        query = query.filter(Task.status == status)
    assignee = request.args.get("assignee_id")
    if assignee:
        try:
            query = query.filter(Task.assignee_id == int(assignee))
        except (TypeError, ValueError):
            return jsonify(error="负责人参数不合法"), 400
    priority = request.args.get("priority")
    if priority in PRIORITY_ORDER:
        query = query.filter(Task.priority == priority)
    tasks = task_service.sort_tasks(query.all())
    return jsonify(items=[task_to_dict(t) for t in tasks], total=len(tasks))


@bp.post("/projects/<int:project_id>/tasks")
@login_required
def create_task(project_id: int):
    project = db.session.get(Project, project_id)
    if project is None:
        return jsonify(error="项目不存在"), 404
    if project.status != "active":
        return jsonify(error="项目已归档，不能再新增任务"), 400
    if len(project.tasks) >= current_app.config["MAX_TASKS_PER_PROJECT"]:
        return jsonify(error="该项目任务数已达上限"), 400

    fields, errors = _read_task_form(request.get_json(silent=True) or {})
    if errors:
        return jsonify(error=errors[0], details=errors), 400

    task = Task(project_id=project.id, status="todo", **fields)
    db.session.add(task)
    db.session.commit()
    return jsonify(message="任务已创建", task=task_to_dict(task)), 201


@bp.get("/tasks/<int:task_id>")
def get_task(task_id: int):
    task = db.session.get(Task, task_id)
    if task is None:
        return jsonify(error="任务不存在"), 404
    return jsonify(task=task_to_dict(task))


@bp.put("/tasks/<int:task_id>")
@login_required
def update_task(task_id: int):
    task = db.session.get(Task, task_id)
    if task is None:
        return jsonify(error="任务不存在"), 404

    fields, errors = _read_task_form(request.get_json(silent=True) or {})
    if errors:
        return jsonify(error=errors[0], details=errors), 400
    for key, value in fields.items():
        setattr(task, key, value)
    db.session.commit()
    return jsonify(message="任务已更新", task=task_to_dict(task))


@bp.delete("/tasks/<int:task_id>")
@manager_required
def delete_task(task_id: int):
    task = db.session.get(Task, task_id)
    if task is None:
        return jsonify(error="任务不存在"), 404
    if task.status != "done":
        return jsonify(error="只能删除已完成的任务，进行中的请先关闭"), 400
    db.session.delete(task)
    db.session.commit()
    return jsonify(message="任务已删除")


@bp.post("/tasks/<int:task_id>/status")
@login_required
def change_status(task_id: int):
    """显式指定目标状态：待办 ⇄ 进行中 → 已完成。"""
    task = db.session.get(Task, task_id)
    if task is None:
        return jsonify(error="任务不存在"), 404
    target = (request.get_json(silent=True) or {}).get("status") or ""
    ok, message = task_service.move_task(task, target)
    if not ok:
        return jsonify(error=message), 400
    return jsonify(message=message, task=task_to_dict(task))


@bp.post("/tasks/<int:task_id>/advance")
@login_required
def advance_status(task_id: int):
    """看板主按钮：待办 → 进行中 → 已完成。"""
    task = db.session.get(Task, task_id)
    if task is None:
        return jsonify(error="任务不存在"), 404
    target = task_service.next_status(task.status)
    if target is None:
        return jsonify(error="已完成的任务请用「重新打开」"), 400
    ok, message = task_service.move_task(task, target)
    if not ok:
        return jsonify(error=message), 400
    return jsonify(message=message, task=task_to_dict(task))


@bp.get("/projects/<int:project_id>/board")
def project_board(project_id: int):
    """看板数据：按状态分三列，列内按优先级/截止日期排序。"""
    project = db.session.get(Project, project_id)
    if project is None:
        return jsonify(error="项目不存在"), 404

    columns = []
    for status in STATUS_ORDER:
        tasks = task_service.sort_tasks([t for t in project.tasks if t.status == status])
        columns.append(
            {
                "status": status,
                "label": STATUS_LABELS[status],
                "count": len(tasks),
                "tasks": [task_to_dict(t) for t in tasks],
            }
        )
    return jsonify(project={"id": project.id, "name": project.name}, columns=columns)
