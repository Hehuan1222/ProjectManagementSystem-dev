"""任务状态流转规则（状态机唯一实现处）。

状态：待办 todo → 进行中 doing → 已完成 done
允许的迁移：
    todo  → doing               （开始处理）
    doing → todo                （退回待办）
    doing → done                （完成）
    done  → doing               （重新打开）
作者：贺欢 2024214353
"""
from ..extensions import db
from ..models import (
    PRIORITY_ORDER,
    STATUS_DOING,
    STATUS_DONE,
    STATUS_LABELS,
    STATUS_TODO,
)

ALLOWED_TRANSITIONS = {
    STATUS_TODO: (STATUS_DOING,),
    STATUS_DOING: (STATUS_TODO, STATUS_DONE),
    STATUS_DONE: (STATUS_DOING,),
}

# 看板上每个状态的主推按钮该推到哪个状态（已完成没有下一步）
NEXT_STATUS = {
    STATUS_TODO: STATUS_DOING,
    STATUS_DOING: STATUS_DONE,
}


def can_move(current: str, target: str) -> bool:
    return target in ALLOWED_TRANSITIONS.get(current, ())


def next_status(current: str):
    return NEXT_STATUS.get(current)


def move_task(task, target: str):
    """把任务流转到目标状态；非法迁移返回 (False, 提示语)。"""
    if target not in STATUS_LABELS:
        return False, f"未知状态：{target}"
    if target == task.status:
        return False, f"任务已经是「{STATUS_LABELS[target]}」"
    if not can_move(task.status, target):
        return (
            False,
            f"不允许从「{STATUS_LABELS.get(task.status, task.status)}」直接变为"
            f"「{STATUS_LABELS[target]}」",
        )
    task.status = target
    db.session.commit()
    return True, f"任务已更新为「{STATUS_LABELS[target]}」"


def sort_tasks(tasks):
    """看板列的排序：高优先级在前，其次按截止日期早的在前，无截止日期的排最后。"""
    def key(task):
        rank = PRIORITY_ORDER.index(task.priority) if task.priority in PRIORITY_ORDER else 1
        due = task.due_date.toordinal() if task.due_date else 99999999
        return (-rank, due, task.id)

    return sorted(tasks, key=key)
