"""演示数据初始化脚本。

作者：贺欢 2024214353

用法：
    python seed.py            # 数据库为空时才写入
    python seed.py --reset    # 清空业务数据后重建
"""
import sys
from datetime import date, timedelta

from app import create_app
from app.extensions import db
from app.models import (
    Project,
    PROJECT_ACTIVE,
    PROJECT_ARCHIVED,
    Task,
    User,
)


def reset_data():
    Task.query.delete()
    Project.query.delete()
    User.query.delete()
    db.session.commit()


def seed():
    today = date.today()

    hehuan = User(username="hehuan", display_name="贺欢", role="manager")
    hehuan.set_password("hehuan123")
    lisi = User(username="lisi", display_name="李思", role="member")
    lisi.set_password("123456")
    wangwu = User(username="wangwu", display_name="王五", role="member")
    wangwu.set_password("123456")
    db.session.add_all([hehuan, lisi, wangwu])
    db.session.commit()

    p1 = Project(
        name="校园二手交易平台",
        description="面向在校学生的二手书与闲置物品交易系统，支持发布商品与站内沟通。",
        owner=hehuan,
        status=PROJECT_ACTIVE,
    )
    p2 = Project(
        name="实验室设备预约系统",
        description="实验室仪器在线预约与使用登记，解决排期冲突问题。",
        owner=hehuan,
        status=PROJECT_ACTIVE,
    )
    p3 = Project(
        name="毕业设计选题系统",
        description="毕业设计选题、双选与成绩归档。",
        owner=hehuan,
        status=PROJECT_ARCHIVED,
    )
    db.session.add_all([p1, p2, p3])
    db.session.commit()

    tasks = [
        # 校园二手交易平台
        Task(project=p1, title="用户注册与登录", description="手机号注册、密码登录、退出",
             status="done", priority="high", assignee=hehuan, due_date=today - timedelta(days=10)),
        Task(project=p1, title="商品发布表单", description="标题、描述、价格、图片地址",
             status="done", priority="high", assignee=lisi, due_date=today - timedelta(days=4)),
        Task(project=p1, title="商品列表与搜索", description="按关键字与分类检索，分页展示",
             status="doing", priority="high", assignee=lisi, due_date=today + timedelta(days=3)),
        Task(project=p1, title="站内消息", description="买卖双方留言板",
             status="todo", priority="medium", assignee=wangwu, due_date=today + timedelta(days=7)),
        Task(project=p1, title="订单与评价", description="下单、确认收货、互相评价",
             status="todo", priority="low", assignee=None, due_date=None),
        # 实验室设备预约系统
        Task(project=p2, title="设备信息维护", description="设备名称、型号、存放位置、负责人",
             status="done", priority="medium", assignee=hehuan, due_date=today - timedelta(days=6)),
        Task(project=p2, title="预约时段冲突校验", description="同一设备同一时段不可重复预约",
             status="doing", priority="high", assignee=wangwu, due_date=today - timedelta(days=2)),
        Task(project=p2, title="使用登记与归还确认", description="扫码登记使用记录",
             status="todo", priority="medium", assignee=lisi, due_date=today + timedelta(days=5)),
        Task(project=p2, title="预约日历视图", description="按周展示各设备占用情况",
             status="todo", priority="low", assignee=None, due_date=None),
        # 毕业设计选题系统（已归档）
        Task(project=p3, title="选题申报", description="教师提交选题",
             status="done", priority="medium", assignee=hehuan, due_date=today - timedelta(days=30)),
        Task(project=p3, title="学生选题双选", description="学生申请、教师确认",
             status="done", priority="high", assignee=lisi, due_date=today - timedelta(days=20)),
    ]
    db.session.add_all(tasks)
    db.session.commit()

    print("演示数据写入完成：")
    print(f"  用户 {User.query.count()} 个，项目 {Project.query.count()} 个，任务 {Task.query.count()} 个")
    print("  项目经理：hehuan / hehuan123（贺欢）")
    print("  成员账号：lisi / 123456（李思），wangwu / 123456（王五）")


def main():
    app = create_app()
    with app.app_context():
        if "--reset" in sys.argv:
            reset_data()
            print("已清空原有业务数据")
        elif User.query.count() > 0:
            print("数据库已有数据，跳过初始化（如需重建请加 --reset）")
            return
        seed()


if __name__ == "__main__":
    main()
