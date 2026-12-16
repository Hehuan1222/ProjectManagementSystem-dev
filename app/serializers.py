"""模型 → JSON 字典（接口返回统一从这里走）。

作者：贺欢 2024214353
"""
from .models import PRIORITY_LABELS, STATUS_LABELS


def user_to_dict(user) -> dict:
    return {
        "id": user.id,
        "username": user.username,
        "display_name": user.display_name,
        "role": user.role,
        "role_label": user.role_label,
        "is_manager": user.is_manager,
    }


def project_to_dict(project, with_stats: bool = True) -> dict:
    data = {
        "id": project.id,
        "name": project.name,
        "description": project.description,
        "status": project.status,
        "status_label": project.status_label,
        "owner": user_to_dict(project.owner) if project.owner else None,
        "created_at": project.created_at.isoformat() if project.created_at else None,
    }
    if with_stats:
        tasks = project.tasks
        done = sum(1 for t in tasks if t.status == "done")
        data["total_tasks"] = len(tasks)
        data["done_tasks"] = done
        data["progress"] = round(done * 100 / len(tasks)) if tasks else 0
    return data


def task_to_dict(task) -> dict:
    return {
        "id": task.id,
        "project_id": task.project_id,
        "title": task.title,
        "description": task.description,
        "status": task.status,
        "status_label": STATUS_LABELS.get(task.status, task.status),
        "priority": task.priority,
        "priority_label": PRIORITY_LABELS.get(task.priority, task.priority),
        "assignee": user_to_dict(task.assignee) if task.assignee else None,
        "due_date": task.due_date.isoformat() if task.due_date else None,
        "created_at": task.created_at.isoformat() if task.created_at else None,
    }
