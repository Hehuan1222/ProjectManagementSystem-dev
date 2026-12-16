"""用户接口：注册 / 登录 / 退出 / 当前用户 / 成员列表。

作者：贺欢 2024214353
"""
from flask import Blueprint, g, jsonify, request, session

from ..extensions import db
from ..models import ROLE_MANAGER, ROLE_MEMBER, User
from ..security import login_required
from ..serializers import user_to_dict

bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""
    display_name = (data.get("display_name") or "").strip()
    role = data.get("role") or ROLE_MEMBER

    errors = []
    if not username or len(username) < 3:
        errors.append("用户名至少 3 个字符")
    if len(password) < 6:
        errors.append("密码至少 6 位")
    if not display_name:
        display_name = username
    if role not in (ROLE_MEMBER, ROLE_MANAGER):
        errors.append("角色只能是项目经理或成员")
    if not errors and User.query.filter_by(username=username).first():
        errors.append("用户名已被注册")
    if errors:
        return jsonify(error=errors[0], details=errors), 400

    user = User(username=username, display_name=display_name, role=role)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    session["user_id"] = user.id
    return jsonify(message="注册成功，已自动登录", user=user_to_dict(user)), 201


@bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""

    user = User.query.filter_by(username=username).first()
    if user is None or not user.check_password(password):
        return jsonify(error="用户名或密码错误"), 401

    session.clear()
    session["user_id"] = user.id
    return jsonify(message=f"欢迎回来，{user.display_name}", user=user_to_dict(user))


@bp.post("/logout")
def logout():
    session.clear()
    return jsonify(message="已退出登录")


@bp.get("/me")
def me():
    if g.get("user") is None:
        return jsonify(user=None, message="未登录"), 200
    return jsonify(user=user_to_dict(g.user))


@bp.get("/users")
@login_required
def list_users():
    """指派负责人用的下拉数据。"""
    users = User.query.order_by(User.id).all()
    return jsonify(items=[user_to_dict(u) for u in users])
