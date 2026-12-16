#!/usr/bin/env python3
"""生成 UML 图（用例图 / 类图 / 状态图）为 SVG。

作者：贺欢 2024214353

用法：
    python docs/uml/generate_diagrams.py
输出：
    docs/uml/images/01_用例图.svg
    docs/uml/images/02_类图.svg
    docs/uml/images/03_状态图.svg
PNG 由浏览器按 2 倍分辨率导出到同目录（见 docs/部署说明.md 附录）。
"""
import math
import pathlib

FONT = "'Microsoft YaHei','Segoe UI',SimHei,sans-serif"
INK = "#1f2933"
MUTED = "#6b7785"
LINE = "#44526b"
ACCENT = "#3b5bdb"
RELATION = "#7c4ddb"
FILL_UC = "#eef2ff"
FILL_HEAD = "#e8edfb"
FILL_STATE = "#f5f7fb"

AUTHOR = "贺欢 2024214353"
HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "images"


class Canvas:
    def __init__(self, width, height, title):
        self.width, self.height, self.title = width, height, title
        self.items = []

    def rect(self, x, y, w, h, fill="none", stroke=LINE, rx=0, dash=None, width=1.4):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.items.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{width}"{d}/>'
        )

    def ellipse(self, cx, cy, rx, ry, fill=FILL_UC, stroke=ACCENT, width=1.5):
        self.items.append(
            f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{width}"/>'
        )

    def circle(self, cx, cy, r, fill=INK, stroke=None, width=1.6):
        s = f' stroke="{stroke}" stroke-width="{width}"' if stroke else ""
        self.items.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"{s}/>')

    def text(self, x, y, content, size=15, anchor="middle", weight="normal", color=INK, style="normal"):
        self.items.append(
            f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" '
            f'text-anchor="{anchor}" font-weight="{weight}" font-style="{style}" '
            f'fill="{color}">{content}</text>'
        )

    def line(self, x1, y1, x2, y2, dash=None, width=1.5, color=LINE):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.items.append(
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" '
            f'stroke-width="{width}"{d}/>'
        )

    def polyline(self, points, dash=None, width=1.5, color=LINE):
        pts = " ".join(f"{x},{y}" for x, y in points)
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.items.append(
            f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="{width}"'
            f'{d} stroke-linejoin="round"/>'
        )

    def path(self, d, fill="none", stroke=LINE, width=1.5, dash=None, marker=True):
        da = f' stroke-dasharray="{dash}"' if dash else ""
        self.items.append(
            f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"{da}'
            f'{" marker-end=\"url(#arrow)\"" if marker else ""}/>'
        )

    def defs(self):
        self.items.insert(
            0,
            f'<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" '
            f'markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{LINE}"/></marker></defs>',
        )

    def arrow(self, x1, y1, x2, y2, dash=None, head="solid", color=LINE, width=1.5):
        self.line(x1, y1, x2, y2, dash=dash, width=width, color=color)
        a = math.atan2(y2 - y1, x2 - x1)
        if head == "solid":
            size, spread = 11, math.radians(22)
            p1 = (x2 - size * math.cos(a - spread), y2 - size * math.sin(a - spread))
            p2 = (x2 - size * math.cos(a + spread), y2 - size * math.sin(a + spread))
            self.items.append(
                f'<polygon points="{x2},{y2} {p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}" fill="{color}"/>'
            )
        elif head == "open":
            size, spread = 13, math.radians(24)
            p1 = (x2 - size * math.cos(a - spread), y2 - size * math.sin(a - spread))
            p2 = (x2 - size * math.cos(a + spread), y2 - size * math.sin(a + spread))
            self.items.append(
                f'<polyline points="{p1[0]:.1f},{p1[1]:.1f} {x2},{y2} {p2[0]:.1f},{p2[1]:.1f}" '
                f'fill="none" stroke="{color}" stroke-width="{width}"/>'
            )

    def diamond(self, x, y, direction="right", size=9):
        if direction == "right":
            pts = [(x, y), (x + size, y - 6), (x + 2 * size, y), (x + size, y + 6)]
        else:
            pts = [(x, y), (x - size, y - 6), (x - 2 * size, y), (x - size, y + 6)]
        p = " ".join(f"{a},{b}" for a, b in pts)
        self.items.append(f'<polygon points="{p}" fill="#ffffff" stroke="{LINE}" stroke-width="1.5"/>')

    def actor(self, cx, cy, label, label_size=16):
        r = 12
        self.circle(cx, cy, r, fill="#ffffff", stroke=LINE, width=1.8)
        self.line(cx, cy + r, cx, cy + r + 34, width=1.8)
        self.line(cx - 20, cy + r + 12, cx + 20, cy + r + 12, width=1.8)
        self.line(cx, cy + r + 34, cx - 15, cy + r + 60, width=1.8)
        self.line(cx, cy + r + 34, cx + 15, cy + r + 60, width=1.8)
        self.text(cx, cy + r + 84, label, size=label_size, weight="600")

    def class_box(self, x, y, name, attrs, methods=(), stereotype=None, abstract=False, w=290):
        header, row = 34, 20
        attr_h = len(attrs) * row + 10
        method_h = (len(methods) * row + 14) if methods else 0
        h = header + attr_h + method_h

        self.rect(x, y, w, h, fill="#ffffff", stroke=LINE, rx=3)
        self.rect(x, y, w, header, fill=FILL_HEAD, stroke=LINE, rx=3)
        self.rect(x, y + header - 6, w, 6, fill=FILL_HEAD, stroke="none")
        self.line(x, y + header, x + w, y + header, width=1.2)
        self.text(x + w / 2, y + 23, name, size=15, weight="700",
                  style="italic" if abstract else "normal")
        if stereotype:
            self.text(x + w / 2, y - 8, f"«{stereotype}»", size=12, color=MUTED, style="italic")

        cursor = y + header + 8
        for item in attrs:
            self.text(x + 12, cursor + 6, item, size=13, anchor="start")
            cursor += row
        if methods:
            cursor += 4
            self.line(x, cursor, x + w, cursor, width=1)
            cursor += 8
            for item in methods:
                self.text(x + 12, cursor + 6, item, size=13, anchor="start")
                cursor += row
        return h

    def state_box(self, cx, cy, label, w=200, h=64, fill=FILL_STATE):
        self.rect(cx - w / 2, cy - h / 2, w, h, fill=fill, stroke=LINE, rx=16, width=1.6)
        self.text(cx, cy + 6, label, size=16, weight="600")

    def title_bar(self, title, subtitle=None):
        self.text(self.width / 2, 40, title, size=22, weight="700")
        if subtitle:
            self.text(self.width / 2, 64, subtitle, size=13, color=MUTED)
        self.text(self.width / 2, self.height - 14, f"{AUTHOR} · 生成脚本 docs/uml/generate_diagrams.py",
                  size=12, color=MUTED)

    def render(self):
        return (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width}" height="{self.height}" '
            f'viewBox="0 0 {self.width} {self.height}">\n'
            f"<title>{self.title}</title>\n"
            f'<rect width="{self.width}" height="{self.height}" fill="#ffffff"/>\n'
            + "\n".join(self.items)
            + "\n</svg>\n"
        )

    def save(self, filename):
        OUT.mkdir(parents=True, exist_ok=True)
        path = OUT / filename
        path.write_text(self.render(), encoding="utf-8")
        print("生成", path)
        return path


def edge(cx, cy, rx, ry, tx, ty):
    """椭圆边界上朝目标点的那一点。"""
    dx, dy = tx - cx, ty - cy
    denom = math.sqrt((dx / rx) ** 2 + (dy / ry) ** 2) or 1
    return cx + dx / denom, cy + dy / denom


# ============================================================
# 1. 用例图
# ============================================================
def use_case_diagram():
    c = Canvas(1400, 980, "用例图")
    c.title_bar("项目管理系统 · 用例图（3 参与者 / 12 用例 / 4 处 include / 1 处 extend）")

    # 系统边界
    c.rect(240, 96, 1010, 838, fill="#fcfdff", stroke=LINE, rx=8, dash="8,6")
    c.text(262, 126, "项目管理系统", size=15, anchor="start", weight="600", color=LINE)

    # 参与者
    c.actor(110, 250, "项目经理")
    c.actor(110, 610, "成员")
    c.actor(1310, 800, "系统定时任务")

    # 左列用例（x=500, rx=105）
    left = [
        ("注册与登录", 150),
        ("创建项目", 250),
        ("归档项目", 350),
        ("新建任务", 450),
        ("编辑任务", 550),
        ("流转任务状态", 650),
        ("删除任务", 750),
        ("查看统计概览", 850),
    ]
    for label, y in left:
        c.ellipse(500, y, 105, 32)
        c.text(500, y + 6, label)

    # 中列用例（x=770, rx=95）
    mid = [("校验操作权限", 450), ("校验状态迁移", 650)]
    for label, y in mid:
        c.ellipse(770, y, 95, 30)
        c.text(770, y + 6, label, size=14)

    # 右列用例（x=1060, rx=100）
    right = [("逾期任务扫描", 700), ("导出统计报表", 850)]
    for label, y in right:
        c.ellipse(1060, y, 100, 30)
        c.text(1060, y + 6, label, size=14)

    # 参与者 → 用例（实线）：端点限制在椭圆左半侧的上下 ±20px，避免斜线穿过相邻椭圆
    def assoc(ax, ay, tx, ty, rx=105, ry=32):
        offset = max(-20, min(20, (ay - ty) * 0.4))
        ey = ty + offset
        ex = tx - rx * math.sqrt(max(0.0, 1 - ((ey - ty) / ry) ** 2))
        c.line(ax + 22, ay, ex, ey, width=1.4)

    # 项目经理：注册与登录 / 创建项目 / 归档项目 / 删除任务
    for cy in (150, 250, 350, 750):
        assoc(110, 250, 500, cy)

    # 成员：注册与登录 / 新建任务 / 编辑任务 / 流转任务状态 / 查看统计概览
    for cy in (150, 450, 550, 650, 850):
        assoc(110, 610, 500, cy)

    # 系统定时任务 → 逾期任务扫描
    c.line(1288, 800, 1160, 700, width=1.4)

    # include（虚线箭头，指向被包含用例）
    includes = [(350, 450, "«include»"), (450, 450, "«include»"), (750, 450, "«include»"), (650, 650, "«include»")]
    for src_y, dst_y, label in includes:
        sx, sy = edge(500, src_y, 105, 32, 770, dst_y)
        dx, dy = edge(770, dst_y, 95, 30, 500, src_y)
        c.arrow(sx, sy, dx, dy, dash="7,5", head="open", color=RELATION, width=1.4)
    c.text(668, 432, "«include»", size=12, color=RELATION, style="italic")
    c.text(668, 482, "«include»", size=12, color=RELATION, style="italic")
    c.text(668, 632, "«include»", size=12, color=RELATION, style="italic")
    c.text(668, 732, "«include»", size=12, color=RELATION, style="italic")

    # extend：导出统计报表 → 查看统计概览（虚线空心箭头指向被扩展用例）
    c.arrow(960, 850, 605, 850, dash="7,5", head="open", color=RELATION, width=1.4)
    c.text(780, 838, "«extend»", size=12, color=RELATION, style="italic")

    c.save("01_用例图.svg")


# ============================================================
# 2. 类图
# ============================================================
def class_diagram():
    c = Canvas(1400, 900, "类图")
    c.title_bar("项目管理系统 · 类图（6 个类：3 个实体 + 1 个服务 + 2 个枚举）")

    # 上排实体
    c.class_box(
        60, 100, "User",
        ["- id : int", "- username : str", "- display_name : str", "- role : str"],
        ["+ check_password(raw) : bool", "+ is_manager() : bool"],
        w=290,
    )
    c.class_box(
        520, 100, "Project",
        ["- id : int", "- name : str", "- description : str", "- status : str", "- owner_id : int"],
        ["+ status_label() : str"],
        w=290,
    )
    c.class_box(
        1070, 100, "Task",
        ["- id : int", "- project_id : int", "- title : str", "- status : str",
         "- priority : str", "- assignee_id : int", "- due_date : date"],
        ["+ status_label() : str"],
        w=300,
    )

    # User 1 -- 0..* Project（负责）
    c.line(350, 185, 520, 185, width=1.5)
    c.text(362, 175, "1", size=13, anchor="start", color=MUTED)
    c.text(508, 175, "0..*", size=13, anchor="end", color=MUTED)
    c.text(435, 175, "负责", size=13, color=LINE)

    # Project 1 ◆-- 0..* Task（包含，组合）
    c.diamond(810, 185, "right")
    c.line(828, 185, 1070, 185, width=1.5)
    c.text(818, 208, "1", size=13, anchor="start", color=MUTED)
    c.text(1058, 175, "0..*", size=13, anchor="end", color=MUTED)
    c.text(950, 175, "包含", size=13, color=LINE)

    # Task 0..* -- 0..1 User（指派 / 负责人）
    c.polyline([(1150, 318), (1150, 480), (205, 480), (205, 278)], width=1.5)
    c.text(1140, 340, "*", size=13, anchor="end", color=MUTED)
    c.text(217, 300, "0..1", size=13, anchor="start", color=MUTED)
    c.text(700, 470, "负责人（可空）", size=13, color=LINE)

    # 下排：服务与枚举
    c.class_box(
        60, 640, "TaskService",
        [],
        ["+ can_move(current, target) : bool", "+ next_status(current) : str",
         "+ move_task(task, target)", "+ sort_tasks(tasks) : list"],
        w=300,
    )
    c.class_box(
        700, 640, "TaskStatus",
        ["todo 待办", "doing 进行中", "done 已完成"],
        stereotype="enumeration",
        w=240,
    )
    c.class_box(
        980, 640, "TaskPriority",
        ["low 低", "medium 中", "high 高"],
        stereotype="enumeration",
        w=240,
    )

    # TaskService ⇢ Task（依赖，虚线）：走左侧通道，避开其它连线
    c.polyline([(120, 640), (120, 400), (1190, 400)], dash="7,5", width=1.4)
    c.arrow(1190, 400, 1190, 324, dash="7,5", head="open", width=1.4)
    c.text(140, 390, "«使用»", size=12, anchor="start", color=RELATION, style="italic")

    # Task ⇢ TaskStatus / TaskPriority（依赖枚举），终点落在框顶非文字处
    c.arrow(1100, 322, 740, 636, dash="7,5", head="open", color=RELATION, width=1.4)
    c.arrow(1290, 322, 1000, 636, dash="7,5", head="open", color=RELATION, width=1.4)
    c.text(980, 560, "«枚举»", size=12, anchor="end", color=RELATION, style="italic")

    c.save("02_类图.svg")


# ============================================================
# 3. 状态图
# ============================================================
def state_diagram():
    c = Canvas(1400, 760, "状态图")
    c.title_bar("项目管理系统 · 任务状态图（待办 → 进行中 → 已完成，可退回/重新打开，完成后可删除）")

    # 状态
    c.state_box(400, 220, "待办 todo")
    c.state_box(760, 220, "进行中 doing")
    c.state_box(1120, 220, "已完成 done")
    c.state_box(1120, 520, "已删除（终态）")

    # 初始状态 → 待办
    c.circle(230, 220, 11)
    c.arrow(245, 220, 296, 220, head="solid")
    c.text(270, 200, "创建任务", size=13, color=MUTED)

    # 待办 → 进行中
    c.arrow(504, 220, 656, 220, head="solid")
    c.text(580, 204, "开始处理", size=13)

    # 进行中 → 待办（退回，贝塞尔弧在下方）
    c.path("M 654 242 C 610 300, 550 300, 506 242", stroke=LINE, width=1.5, marker=False)
    c.items.append(f'<polygon points="506,242 518,247 512,256" fill="{LINE}"/>')
    c.text(580, 306, "退回待办", size=13)

    # 进行中 → 已完成
    c.arrow(864, 220, 1016, 220, head="solid")
    c.text(940, 204, "标记完成", size=13)

    # 已完成 → 进行中（重新打开）
    c.path("M 1014 242 C 970 300, 910 300, 866 242", stroke=LINE, width=1.5, marker=False)
    c.items.append(f'<polygon points="866,242 878,247 872,256" fill="{LINE}"/>')
    c.text(940, 306, "重新打开", size=13)

    # 已完成 → 已删除
    c.arrow(1120, 254, 1120, 486, head="solid")
    c.text(1134, 360, "删除任务（仅项目经理）", size=13, anchor="start")

    # 终态牛眼
    c.circle(1120, 640, 14, fill="#ffffff", stroke=LINE, width=1.8)
    c.circle(1120, 640, 8)
    c.arrow(1120, 554, 1120, 622, head="solid")

    # 图例说明
    c.text(70, 430, "说明：状态常量定义在 app/models.py（STATUS_TODO / STATUS_DOING / STATUS_DONE），",
           size=13, anchor="start", color=MUTED)
    c.text(70, 454, "合法迁移表在 app/services/task_service.py 的 ALLOWED_TRANSITIONS，",
           size=13, anchor="start", color=MUTED)
    c.text(70, 478, "删除只允许「已完成」且需项目经理权限（api/tasks.py delete_task）。",
           size=13, anchor="start", color=MUTED)

    c.save("03_状态图.svg")


if __name__ == "__main__":
    use_case_diagram()
    class_diagram()
    state_diagram()
