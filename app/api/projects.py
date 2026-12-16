"""项目接口：列表 / 新建 / 详情 / 编辑 / 归档。

作者：贺欢 2024214353
"""
from flask import Blueprint, g, jsonify, request

from ..extensions import db
from ..models import PROJECT_ACTIVE, PROJECT_ARCHIVED, Project
from ..security import forbidden, login_required, manager_required
from ..serializers import project_to_dict

bp = Blueprint("projects", __name__, url_prefix="/api/projects")


def _read_project_form(data: dict):
    name = (data.get("name") or "").strip()
    description = (data.get("description") or "").strip()
    errors = []
    if not name:
        errors.append("项目名称不能为空")
    elif len(name) > 80:
        errors.append("项目名称不能超过 80 个字符")
    return name, description, errors


@bp.get("")
def list_projects():
    status = request.args.get("status")
    query = Project.query.order_by(Project.id.desc())
    if status:
        query = query.filter(Project.status == status)
    return jsonify(
        items=[project_to_dict(p) for p in query.all()],
        total=query.count(),
    )


@bp.get("/<int:project_id>")
def get_project(project_id: int):
    project = db.session.get(Project, project_id)
    if project is None:
        return jsonify(error="项目不存在"), 404
    return jsonify(project=project_to_dict(project))


@bp.post("")
@login_required
def create_project():
    data = request.get_json(silent=True) or {}
    name, description, errors = _read_project_form(data)
    if errors:
        return jsonify(error=errors[0], details=errors), 400

    project = Project(
        name=name,
        description=description,
        owner_id=g.user.id,
        status=PROJECT_ACTIVE,
    )
    db.session.add(project)
    db.session.commit()
    return jsonify(message="项目创建成功", project=project_to_dict(project)), 201


@bp.put("/<int:project_id>")
@login_required
def update_project(project_id: int):
    project = db.session.get(Project, project_id)
    if project is None:
        return jsonify(error="项目不存在"), 404
    if project.owner_id != g.user.id and not g.user.is_manager:
        return forbidden("只有项目负责人可以修改项目")

    data = request.get_json(silent=True) or {}
    name, description, errors = _read_project_form(data)
    if errors:
        return jsonify(error=errors[0], details=errors), 400

    project.name = name
    project.description = description
    db.session.commit()
    return jsonify(message="项目已更新", project=project_to_dict(project))


@bp.post("/<int:project_id>/archive")
@manager_required
def archive_project(project_id: int):
    project = db.session.get(Project, project_id)
    if project is None:
        return jsonify(error="项目不存在"), 404
    if project.status == PROJECT_ARCHIVED:
        return jsonify(error="项目已经是归档状态"), 400
    project.status = PROJECT_ARCHIVED
    db.session.commit()
    return jsonify(message="项目已归档", project=project_to_dict(project))
