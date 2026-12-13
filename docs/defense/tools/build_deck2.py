# -*- coding: utf-8 -*-
"""生成 CampusOverflow 答辩 PPTX（D1 v2，按模板 A 的 14 页结构扩到 16 页）。
硬约束：16:9、12–16 页、所有文字 >= 20 pt、一页一结论、页脚含团队编号与页码。
"""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

INK = RGBColor(0x0F, 0x17, 0x2A)
MUTED = RGBColor(0x55, 0x60, 0x74)
ACCENT = RGBColor(0x1D, 0x4E, 0xD8)
ACCENT2 = RGBColor(0x0B, 0x8A, 0x5E)
WARN = RGBColor(0xB4, 0x53, 0x09)
DANGER = RGBColor(0xA8, 0x1E, 0x12)
LIGHT = RGBColor(0xEF, 0xF3, 0xFA)
LINE = RGBColor(0xDB, 0xE2, 0xEE)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
FONT = "Microsoft YaHei"
TOTAL = 16
TEAM = "CampusOverflow · 团队 09"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
blank = prs.slide_layouts[6]


def set_font(run, size, bold=False, color=INK):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = FONT
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:latin", "a:ea", "a:cs"):
        el = rPr.find(qn(tag))
        if el is None:
            el = rPr.makeelement(qn(tag), {})
            rPr.append(el)
        el.set("typeface", FONT)


def textbox(slide, l, t, w, h, anchor=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    return tf


def line(tf, text, size=22, bold=False, color=INK, first=False, space_after=0,
         space_before=0, spacing=1.15, align=PP_ALIGN.LEFT):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.alignment = align
    p.space_after = Pt(space_after)
    p.space_before = Pt(space_before)
    p.line_spacing = spacing
    r = p.add_run()
    r.text = text
    set_font(r, size, bold, color)
    return p


def rect(slide, l, t, w, h, color, edge=None):
    shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(l), Inches(t), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = color
    if edge is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = edge
        shp.line.width = Pt(1)
    shp.shadow.inherit = False
    return shp


def chrome(slide, idx, kicker, title, who=""):
    rect(slide, 0, 0, 0.16, 7.5, ACCENT)
    tf = textbox(slide, 0.8, 0.42, 9.4, 0.4)
    line(tf, kicker, 20, True, ACCENT, first=True)
    if who:
        tf = textbox(slide, 9.9, 0.42, 2.5, 0.4)
        line(tf, "主讲 " + who, 20, False, MUTED, first=True, align=PP_ALIGN.RIGHT)
    tf = textbox(slide, 0.8, 0.86, 11.9, 0.72)
    line(tf, title, 28, True, INK, first=True, spacing=1.05)
    rect(slide, 0.8, 1.66, 11.6, 0.02, LINE)
    tf = textbox(slide, 0.8, 7.02, 6.2, 0.36)
    line(tf, TEAM, 20, False, MUTED, first=True)
    tf = textbox(slide, 10.9, 7.02, 1.5, 0.36)
    line(tf, "%02d / %d" % (idx, TOTAL), 20, False, MUTED, first=True, align=PP_ALIGN.RIGHT)


def bullets(slide, items, top=2.0, size=22, gap=16, left=0.8, width=11.6):
    tf = textbox(slide, left, top, width, 4.3)
    for i, it in enumerate(items):
        line(tf, "●  " + it, size, False, INK, first=(i == 0), space_after=gap, spacing=1.1)


def tiles(slide, data, top=2.0, num_size=44, cap_size=20, height=2.4, gap=0.22, left=0.8, total=11.6):
    n = len(data)
    w = (total - gap * (n - 1)) / n
    for i, (num, cap, color) in enumerate(data):
        x = left + i * (w + gap)
        rect(slide, x, top, w, height, LIGHT, edge=LINE)
        tf = textbox(slide, x + 0.24, top + 0.28, w - 0.45, 0.9)
        line(tf, num, num_size, True, color, first=True)
        tf2 = textbox(slide, x + 0.24, top + 1.2, w - 0.45, 1.1)
        for j, cap_line in enumerate(cap.split("\n")):
            line(tf2, cap_line, cap_size, False, MUTED, first=(j == 0), space_after=2)


# 01 封面 ----------------------------------------------------------------
s = prs.slides.add_slide(blank)
rect(s, 0, 0, 13.333, 7.5, INK)
rect(s, 0, 0, 0.26, 7.5, ACCENT)
tf = textbox(s, 1.1, 1.30, 11.2, 0.5)
line(tf, "软件工程课程贯穿项目 · 团队 09", 20, True, RGBColor(0x9A, 0xB8, 0xFF), first=True)
tf = textbox(s, 1.1, 1.82, 11.2, 1.2)
line(tf, "CampusOverflow", 54, True, WHITE, first=True)
tf = textbox(s, 1.1, 2.92, 11.2, 0.8)
line(tf, "按课程组织的校园问答平台", 32, True, WHITE, first=True)
tf = textbox(s, 1.1, 4.05, 11.2, 0.5)
line(tf, "模块化单体 · DDD 四个限界上下文 · Scrum 五段迭代", 22, False, RGBColor(0xC9, 0xD5, 0xEA), first=True)
tf = textbox(s, 1.1, 4.95, 11.2, 1.4)
line(tf, "黄嘉胜（PO） · H-Canopy（SM） · 涂齐辉 · Twh743 · 1311948", 22, False, WHITE, first=True, space_after=6)
line(tf, "仓库：github.com/hbuas-se-2026fall/cs2412-team09-campus-overflow", 20, False, RGBColor(0x9A, 0xB8, 0xFF), space_after=6)
line(tf, "2026 年 12 月 · 答辩", 20, False, RGBColor(0x9A, 0xB8, 0xFF))

# 02 项目概述 -------------------------------------------------------------
s = prs.slides.add_slide(blank)
chrome(s, 2, "01 概述", "一句话：让课程问题留在站内，被检索、被采纳、被认证", who="①")
tf = textbox(s, 0.8, 1.95, 11.6, 1.0)
line(tf, "目标用户：学生、教师、助教、管理员，权限按课程成员角色授予", 22, False, INK, first=True)
tiles(s, [("9", "个必做模块\n全部完成", ACCENT),
          ("3", "个选做模块\n2 完成 1 部分", ACCENT2),
          ("1", "条不做\nUS-12 封禁", DANGER)], top=3.0, height=2.2, num_size=40)
tf = textbox(s, 0.8, 5.45, 11.6, 1.2)
line(tf, "与群聊的差别：问题归属课程、答案可采纳可认证、贡献进声誉账本。", 22, False, INK, first=True, space_after=6)
line(tf, "没做的 US-12 是主动砍的：缺审计闭环，宁可缺，也不留半成品。", 20, False, MUTED)

# 03 团队与分工 -----------------------------------------------------------
s = prs.slides.add_slide(blank)
chrome(s, 3, "02 团队", "5 人 5 个方向，每人都有代码、测试和评审", who="①")
rows = [("黄嘉胜 ①", "PO · 需求口径", "提问、浏览、范围声明", "#1 #6 #91"),
        ("H-Canopy ②", "SM · Q&A 领域", "采纳、投票、过程记录", "#4 #23 #74"),
        ("涂齐辉 ③", "开发", "教师认证、@ 提及、课程成员", "#3 #81 #93"),
        ("Twh743 ④", "开发 · QA", "中文检索、通知、移动端", "#8 #71 #78"),
        ("1311948 ⑤", "开发 · 部署", "悬赏、排行榜、容器化", "#17 #63 #89")]
top = 1.92
for i, (who, role, mod, prs_) in enumerate(rows):
    y = top + i * 0.86
    rect(s, 0.8, y, 11.6, 0.73, LIGHT if i % 2 == 0 else WHITE, edge=LINE)
    tf = textbox(s, 1.0, y + 0.10, 2.4, 0.6)
    line(tf, who, 20, True, INK, first=True)
    tf = textbox(s, 3.35, y + 0.10, 2.6, 0.6)
    line(tf, role, 20, False, ACCENT, first=True)
    tf = textbox(s, 6.0, y + 0.10, 4.6, 0.6)
    line(tf, mod, 20, False, INK, first=True)
    tf = textbox(s, 10.55, y + 0.10, 1.7, 0.6)
    line(tf, prs_, 20, False, MUTED, first=True, align=PP_ALIGN.RIGHT)
tf = textbox(s, 0.8, 6.38, 11.6, 0.5)
line(tf, "规则：合并前至少 1 名非作者 Approve；PO/SM 不轮值，5 人规模下交接成本高于收益。", 20, False, MUTED, first=True)

# 04 敏捷过程 -------------------------------------------------------------
s = prs.slides.add_slide(blank)
chrome(s, 4, "02 过程", "五段迭代 123 点完成 116，Sprint 4 主动只做 61%", who="②")
data = [("S0", "12/12", "100%"), ("S1", "52/52", "100%"), ("S2", "26/26", "100%"),
        ("S3", "27/27", "100%"), ("S4", "11/18", "61%")]
x0, w, gap = 0.8, 2.1, 0.18
for i, (name, pts, rate) in enumerate(data):
    x = x0 + i * (w + gap)
    col = ACCENT2 if rate == "100%" else WARN
    rect(s, x, 1.95, w, 1.85, LIGHT, edge=LINE)
    tf = textbox(s, x + 0.16, 2.02, w - 0.3, 0.4)
    line(tf, name, 20, True, MUTED, first=True)
    tf = textbox(s, x + 0.16, 2.45, w - 0.3, 0.5)
    line(tf, pts, 24, True, col, first=True)
    tf = textbox(s, x + 0.16, 3.02, w - 0.3, 0.5)
    line(tf, rate, 22, True, col, first=True)
s.shapes.add_picture(r"C:\Users\NBPY\Doubao\d2-final-20261213\fig-2-1-burndown.png",
                     Inches(0.8), Inches(4.05), width=Inches(7.4))
tf = textbox(s, 8.5, 4.05, 3.9, 2.2)
line(tf, "燃尽图含理想线", 20, True, INK, first=True, space_after=6)
line(tf, "Sprint 4 剩下的 7 点转成文档与部署收尾", 20, False, MUTED, space_after=6)
line(tf, "周期不统一：按 W1–W15 组织，不编造两周一段去凑模板", 20, False, MUTED)

# 05 需求 ---------------------------------------------------------------
s = prs.slides.add_slide(blank)
chrome(s, 5, "03 需求", "14 条故事：12 条交付、1 条部分、1 条不做", who="①")
tiles(s, [("14", "条故事\nP0 6 · P1 5 · P2 3", ACCENT),
          ("12", "条完整交付\nUS-01 ～ US-11", ACCENT2),
          ("1", "条部分交付\nUS-13 助教改角色", WARN),
          ("1", "条不做\nUS-12 封禁", DANGER)], top=2.0, height=2.35)
tf = textbox(s, 0.8, 4.75, 11.6, 1.7)
line(tf, "能收敛，是因为按「找答案 → 提问 → 作答 → 互动 → 沉淀」画了故事地图，", 22, False, INK, first=True, space_after=6)
line(tf, "一个用户活动正好对应一个限界上下文。", 22, False, INK, space_after=10)
line(tf, "没做的两条是 Sprint 4 主动砍的：封禁缺审计闭环，宁可缺，也不留半成品。", 20, False, MUTED)

# 06 验收标准 -----------------------------------------------------------
s = prs.slides.add_slide(blank)
chrome(s, 6, "03 需求", "验收标准写成 GWT，和代码一起版本化", who="①")
bullets(s, [
    "采纳后 acceptedAnswerId 指向 A1，回答者声誉 +15",
    "自问自答在应用层被拦，声誉 +0（PR #49 补的规则）",
    "已采纳的问题再次采纳返回 409 / QA-2002，不重复记账",
    "非提问者采纳返回 403 / QA-3001，数据不变",
    "投票按「新效果 − 旧效果」记增量，每人每日上限 200",
], top=2.0, gap=20)
tf = textbox(s, 0.8, 5.6, 11.6, 1.0)
line(tf, "6 条 GWT 落在 docs/backlog/stories/*.feature，与代码同仓、同版本。", 20, False, ACCENT, first=True, space_after=6)
line(tf, "评审时逐条对照，边界不用嘴解释。", 20, False, MUTED)

# 07 架构 ---------------------------------------------------------------
s = prs.slides.add_slide(blank)
chrome(s, 7, "04 设计", "27 个模块：四个上下文 + 平台层", who="③")
ctx = [("Q&A 问答", "提问、回答\n投票、采纳\n教师认证、悬赏", ACCENT),
       ("Identity 身份", "注册登录、课程\n成员与角色\n权限位", ACCENT),
       ("Reputation 声誉", "声誉账本、徽章\n排行榜\n悬赏结算", ACCENT2),
       ("Discovery 发现", "中文检索\n相关问题\n@ 提及、通知", ACCENT2)]
w0, gap = (11.6 - 0.22 * 3) / 4, 0.22
for i, (name, desc, color) in enumerate(ctx):
    x = 0.8 + i * (w0 + gap)
    rect(s, x, 1.95, w0, 0.55, color)
    tf = textbox(s, x + 0.18, 2.06, w0 - 0.3, 0.35)
    line(tf, name, 20, True, WHITE, first=True)
    rect(s, x, 2.5, w0, 1.65, LIGHT, edge=LINE)
    tf = textbox(s, x + 0.18, 2.64, w0 - 0.32, 1.4)
    for j, dl in enumerate(desc.split("\n")):
        line(tf, dl, 20, False, INK, first=(j == 0), space_after=4)
tf = textbox(s, 0.8, 4.25, 11.6, 2.2)
line(tf, "每个上下文内再分五层：api → interfaces → application → domain → infrastructure。",
     22, False, INK, first=True, space_after=8)
line(tf, "19 张表、14 个控制器，REST 统一前缀 /api/v1；domain 层零框架依赖。",
     22, False, INK, space_after=8)
line(tf, "初始版本的注册登录与安全骨架被复用，没有推倒重来（详见 D2 第 4.2 节）。",
     20, False, MUTED)

# 08 边界 ---------------------------------------------------------------
s = prs.slides.add_slide(blank)
chrome(s, 8, "04 设计", "分层边界由 8 条 ArchUnit 规则在 CI 里守住", who="③")
bullets(s, [
    "domain 出现 Spring 导入，构建立刻红",
    "跨上下文只能依赖 *-api，直连 domain 即红",
    "上下文之间不允许循环依赖，出现环即失败",
    "依赖方向由外向内，infrastructure 不被 domain 反向引用",
    "api 包只依赖 JDK；表名必须带 id_ / qa_ / rep_ / dis_ 前缀",
], top=2.0, gap=20)
tf = textbox(s, 0.8, 5.9, 11.6, 0.5)
line(tf, "8 周里架构漂移都被当场拦下，没有一次是事后考古才发现的。", 20, False, ACCENT, first=True)

# 09 发件箱 -------------------------------------------------------------
s = prs.slides.add_slide(blank)
chrome(s, 9, "04 设计", "采纳不直接改声誉，交给发件箱做最终一致", who="③")
steps = [("1", "采纳成功，同事务写\n一条 outbox_event"),
         ("2", "中继每 500 ms 轮询\n批量 100，重试 10 次"),
         ("3", "消费端查\nprocessed_event\n幂等记账")]
for i, (n, txt) in enumerate(steps):
    x = 0.8 + i * 4.02
    rect(s, x, 1.95, 3.45, 1.98, LIGHT, edge=LINE)
    tf = textbox(s, x + 0.25, 2.08, 1.0, 0.55)
    line(tf, n, 30, True, ACCENT, first=True)
    tf = textbox(s, x + 0.25, 2.6, 2.95, 1.1)
    for j, sl in enumerate(txt.split("\n")):
        line(tf, sl, 20, False, INK, first=(j == 0), space_after=2)
    if i < 2:
        tf = textbox(s, x + 3.45, 2.72, 0.55, 0.5)
        line(tf, "→", 28, True, MUTED, first=True, align=PP_ALIGN.CENTER)
tf = textbox(s, 0.8, 4.15, 11.6, 1.6)
line(tf, "至少一次投递 + 幂等消费，保证不重复记账。", 22, False, INK, first=True, space_after=8)
line(tf, "业务唯一键 (event_id, user_id, reason) 做二次兜底；每天 03:30 账本对账。",
     22, False, INK)
tf = textbox(s, 0.8, 5.5, 11.6, 1.0)
line(tf, "代价：每个消费者都得写幂等，写漏不会报错，只会在生产重复结算——所以每个消费者都有重放测试。",
     20, False, MUTED, first=True)

# 10 检索 ---------------------------------------------------------------
s = prs.slides.add_slide(blank)
chrome(s, 10, "04 设计", "中文检索用 ngram 全文索引，代价是单字召回差", who="④")
bullets(s, [
    "标题正文剥掉 Markdown 后写入 dis_search_doc",
    "用 FULLTEXT … WITH PARSER ngram 建全文索引",
    "引擎可切 fulltext / like，用来对照召回差异",
    "限制一：ngram 切 2 字，单个汉字查询召回差",
    "限制二：排序只能用 MATCH 打分，不能按课程加权",
], top=2.0, gap=20)
tf = textbox(s, 0.8, 5.9, 11.6, 0.5)
line(tf, "取舍：先用数据库自带能力顶住，5 人 8 周的团队加不起 Elasticsearch。", 20, False, ACCENT, first=True)

# 11 质量 ---------------------------------------------------------------
s = prs.slides.add_slide(blank)
chrome(s, 11, "05 测试", "130 个用例、77.9% 覆盖、5 条端到端连跑 10 轮", who="④")
tiles(s, [("130", "24 个测试类\n0 失败 0 跳过", ACCENT),
          ("77.9%", "覆盖 480/616\n门禁 ≥ 70%", ACCENT2),
          ("10/10", "轮全绿\n50 次 0 失败", ACCENT2),
          ("3", "Testcontainers\n真库，非 Mock", ACCENT)], top=2.0, height=2.35)
tf = textbox(s, 0.8, 4.75, 11.6, 1.8)
line(tf, "四模块拆开：81.8% / 78.7% / 77.5% / 72.5%，任一低于 70% 即构建失败。",
     22, False, INK, first=True, space_after=8)
line(tf, "130 可逐项验算：122 → +1 → +6 → +1（PR #49 / #59 / #62）。", 20, False, MUTED, space_after=6)
line(tf, "端到端 5 条用例每轮 16.6–20.3 s，均值 17.9 s，波动 ≤ 3.7 s。", 20, False, MUTED)

# 12 协作 ---------------------------------------------------------------
s = prs.slides.add_slide(blank)
chrome(s, 12, "06 协作", "110 次提交、73 个 PR、69 次评审", who="②")
tiles(s, [("110", "非合并提交\n①34 ②22 ③21\n④23 ⑤10", ACCENT),
          ("73", "已合并 PR\n无一个绕过评审", ACCENT2),
          ("69", "次评审\n①10 ②17 ③23\n④13 ⑤6", ACCENT),
          ("15", "关闭 Issue\nCloses # 关联", ACCENT2)], top=2.0, height=2.35, cap_size=18)
tf = textbox(s, 0.8, 4.75, 11.6, 1.7)
line(tf, "规则：合并前至少 1 名非作者 Approve，五人在章程上全部签字。",
     22, False, INK, first=True, space_after=8)
line(tf, "口径：截至 2026-12-13 由 git 与 GitHub API 实测；材料一律带时点", 20, False, MUTED)

# 13 评审示例 -----------------------------------------------------------
s = prs.slides.add_slide(blank)
chrome(s, 13, "06 协作", "评审不是盖章：两次都真的改掉了东西", who="②")
pairs = [("PR #68 · 演示脚本的 down -v",
          "脚本写 down -v，-v 会连数据卷一起删；\n演示中途清库，等于每次从空库开始。\n改为 down，删卷单独成显式一步。",
          ACCENT),
         ("PR #70 · E2E 的选择器",
          "新用例选中隐藏元素，\n断言永远为真，测不出问题。\n评审要求改可见性断言。\n之后端到端能真的红。",
          ACCENT2)]
for i, (hd, body, color) in enumerate(pairs):
    x = 0.8 if i == 0 else 6.35
    rect(s, x, 1.95, 0.09, 2.55, color)
    tf = textbox(s, x + 0.3, 2.0, 5.2, 0.5)
    line(tf, hd, 22, True, color, first=True)
    tf = textbox(s, x + 0.3, 2.6, 5.2, 2.6)
    for j, bl in enumerate(body.split("\n")):
        line(tf, bl, 20, False, INK, first=(j == 0), space_after=10)
tf = textbox(s, 0.8, 5.1, 11.6, 0.5)
line(tf, "两条都发生在答辩材料自己身上：评审不分代码还是文档。", 20, False, MUTED, first=True)

# 14 演示 ---------------------------------------------------------------
s = prs.slides.add_slide(blank)
chrome(s, 14, "07 现场演示", "接下来现场跑：6 分钟，从空库到采纳", who="⑤")
bullets(s, [
    "起栈：compose up -d（产品形态）／jar + vite（本次录屏）",
    "账号 admin01 / T2001 / 2023001，密码统一 Campus2026",
    "演示数据：20 个问题、7 个标签、6 个账号",
    "路线：筛选 → 提问 → 回答 → 采纳 → 声誉 +15 → 通知",
    "起不来 2 分钟内切备用录屏，不现场硬修",
], top=2.0, gap=18)
tf = textbox(s, 0.8, 6.0, 11.6, 0.5)
line(tf, "必须同时激活 dev,demo 两个 profile，否则演示账号登录会失败。", 20, False, ACCENT, first=True)

# 15 遗留 ---------------------------------------------------------------
s = prs.slides.add_slide(blank)
chrome(s, 15, "08 遗留", "还欠什么，我们自己先说：四件事没做完", who="①")
bullets(s, [
    "US-12 封禁与删违规：不做（wont），缺审计闭环",
    "US-13 助教改角色：部分交付，仅教师 / 管理员可改",
    "前端没有单元测试：靠 lint + typecheck + build 兜底",
    "性能未压测：目标 200 并发 / P95 500 ms，未验证",
], top=2.0, gap=20)
tf = textbox(s, 0.8, 5.15, 11.6, 1.4)
line(tf, "如实交代：E2E 手动触发、不进 PR 门禁；公网 compose 方案未在真实服务器验证。",
     20, False, MUTED, first=True, space_after=8)
line(tf, "若重来会改一项：第一天就把看板与 CI 建在组织下，而不是私人账号。", 20, False, MUTED)

# 16 结束 ---------------------------------------------------------------
s = prs.slides.add_slide(blank)
rect(s, 0, 0, 13.333, 7.5, INK)
rect(s, 0, 0, 0.26, 7.5, ACCENT)
tf = textbox(s, 1.1, 2.2, 11.2, 1.0)
line(tf, "谢谢聆听", 48, True, WHITE, first=True)
tf = textbox(s, 1.1, 3.3, 11.2, 0.5)
line(tf, "CampusOverflow · 团队 09 · 2026 年 12 月", 24, False, RGBColor(0xC9, 0xD5, 0xEA), first=True)
tf = textbox(s, 1.1, 4.2, 11.2, 1.0)
line(tf, "仓库：hbuas-se-2026fall/cs2412-team09-campus-overflow", 20, False, WHITE, first=True, space_after=6)
line(tf, "材料：docs/defense/ · 代码：main / v1.0-final", 20, False, RGBColor(0x9A, 0xB8, 0xFF))
tf = textbox(s, 1.1, 5.7, 11.2, 0.7)
line(tf, "Q & A", 30, True, WHITE, first=True)

out = r"C:\Users\NBPY\Doubao\d2-final-20261213\D1-答辩演示文稿.pptx"
prs.save(out)
print("saved", out, "slides", len(prs.slides))

