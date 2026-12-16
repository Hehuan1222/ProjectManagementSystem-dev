"""项目配置。

作者：贺欢 2024214353

所有可调参数集中在 Config 类，云主机上可通过环境变量覆盖默认值。
"""
import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    """默认配置（开发环境与云上演示环境共用）。"""

    # 会话加密密钥：生产环境应通过环境变量 SECRET_KEY 注入
    SECRET_KEY = os.environ.get("SECRET_KEY", "pms-2024214353-secret")

    # 数据库：默认项目目录下的 SQLite 文件；设置 DATABASE_URL 即可切换 MySQL/PostgreSQL
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", "sqlite:///" + os.path.join(BASE_DIR, "project.db")
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # ---------------- 业务规则 ----------------
    MAX_TASKS_PER_PROJECT = 200   # 单个项目的任务数上限
    OVERDUE_GRACE_DAYS = 0        # 截止日期后多少天算逾期（0 = 当天即算）


class TestConfig(Config):
    """测试配置：使用内存数据库，避免污染开发数据。"""

    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
