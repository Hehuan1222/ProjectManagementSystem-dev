"""统计接口：仪表盘用的汇总数字。

作者：贺欢 2024214353
"""
from datetime import date, timedelta

from flask import Blueprint, current_app, jsonify

from ..extensions import db
from ..models import Project, STATUS_DONE, STATUS_DOING, STATUS_TODO, Task, User
from ..serializers import task_to_dict

bp = Blueprint("stats", __name__, url_prefix="/api/stats")


@bp.get("/overview")
def overview():
    tasks = Task.query.all()
    projects = Project.query.all()
    total = len(tasks)
    counts = {s: sum(1 for t in tasks if t.status == s) for s in (STATUS_TODO, STATUS_DOING, STATUS_DONE)}

    grace = current_app.config["OVERDUE_GRACE_DAYS"]
    today = date.today()
    deadline = today - timedelta(days=grace)
    overdue = [t for t in tasks if t.due_date and t.due_date < deadline and t.status != STATUS_DONE]

    by_assignee = []
    for user in User.query.order_by(User.id).all():
        mine = [t for t in tasks if t.assignee_id == user.id]
        if not mine:
            continue
        by_assignee.append(
            {
                "user_id": user.id,
                "display_name": user.display_name,
                "total": len(mine),
                "done": sum(1 for t in mine if t.status == STATUS_DONE),
            }
        )

    return jsonify(
        projects=len(projects),
        active_projects=sum(1 for p in projects if p.status == "active"),
        total_tasks=total,
        todo=counts[STATUS_TODO],
        doing=counts[STATUS_DOING],
        done=counts[STATUS_DONE],
        completion_rate=round(counts[STATUS_DONE] * 100 / total) if total else 0,
        overdue_count=len(overdue),
        overdue=[task_to_dict(t) for t in overdue],
        by_assignee=by_assignee,
    )
