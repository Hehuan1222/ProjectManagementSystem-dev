"""数据模型：用户 User、项目 Project、任务 Task。

作者：贺欢 2024214353
"""
from datetime import datetime, timezone

from werkzeug.security import check_password_hash, generate_password_hash

from .extensions import db

# ---------------- 常量 ----------------
ROLE_MANAGER = "manager"   # 项目经理：可创建/归档项目、删除任务
ROLE_MEMBER = "member"     # 成员：可新建、编辑、流转任务

PROJECT_ACTIVE = "active"
PROJECT_ARCHIVED = "archived"
PROJECT_STATUS_LABELS = {
    PROJECT_ACTIVE: "进行中",
    PROJECT_ARCHIVED: "已归档",
}

STATUS_TODO = "todo"
STATUS_DOING = "doing"
STATUS_DONE = "done"
STATUS_LABELS = {
    STATUS_TODO: "待办",
    STATUS_DOING: "进行中",
    STATUS_DONE: "已完成",
}
STATUS_ORDER = (STATUS_TODO, STATUS_DOING, STATUS_DONE)

PRIORITY_LOW = "low"
PRIORITY_MEDIUM = "medium"
PRIORITY_HIGH = "high"
PRIORITY_LABELS = {
    PRIORITY_LOW: "低",
    PRIORITY_MEDIUM: "中",
    PRIORITY_HIGH: "高",
}
PRIORITY_ORDER = (PRIORITY_LOW, PRIORITY_MEDIUM, PRIORITY_HIGH)


def utcnow() -> datetime:
    """当前 UTC 时间（无时区，存库统一口径）。Python 3.12 起 utcnow() 已弃用。"""
    return datetime.now(timezone.utc).replace(tzinfo=None)


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(40), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    display_name = db.Column(db.String(40), nullable=False)
    role = db.Column(db.String(20), nullable=False, default=ROLE_MEMBER)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    def set_password(self, raw: str) -> None:
        self.password_hash = generate_password_hash(raw)

    def check_password(self, raw: str) -> bool:
        return check_password_hash(self.password_hash, raw)

    @property
    def is_manager(self) -> bool:
        return self.role == ROLE_MANAGER

    @property
    def role_label(self) -> str:
        return "项目经理" if self.is_manager else "成员"


class Project(db.Model):
    __tablename__ = "projects"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    description = db.Column(db.Text, nullable=False, default="")
    status = db.Column(db.String(20), nullable=False, default=PROJECT_ACTIVE)
    owner_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    owner = db.relationship("User", backref="owned_projects")
    tasks = db.relationship(
        "Task",
        back_populates="project",
        cascade="all, delete-orphan",
        order_by="Task.id",
    )

    @property
    def status_label(self) -> str:
        return PROJECT_STATUS_LABELS.get(self.status) or str(self.status)


class Task(db.Model):
    __tablename__ = "tasks"

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey("projects.id"), nullable=False)
    title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=False, default="")
    status = db.Column(db.String(20), nullable=False, default=STATUS_TODO)
    priority = db.Column(db.String(20), nullable=False, default=PRIORITY_MEDIUM)
    assignee_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    due_date = db.Column(db.Date, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    project = db.relationship("Project", back_populates="tasks")
    assignee = db.relationship("User", backref="assigned_tasks")

    @property
    def status_label(self) -> str:
        return STATUS_LABELS.get(self.status) or str(self.status)

    @property
    def priority_label(self) -> str:
        return PRIORITY_LABELS.get(self.priority) or str(self.priority)
