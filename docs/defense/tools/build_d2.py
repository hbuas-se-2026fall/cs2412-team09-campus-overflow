# -*- coding: utf-8 -*-
"""按《CampusOverflow 项目总结报告模板》(模板 B) 生成 D2 报告 DOCX。"""
import os
import copy
import json
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from PIL import Image

TEMPLATE = r"C:\Users\NBPY\Doubao\templates-20261213\D1-D2模板.docx"
WORK = r"C:\Users\NBPY\Doubao\d2-final-20261213"
REPO = r"C:\Users\NBPY\IdeaProjects\campus-overflow-seeder\docs\defense"
OUT = os.environ.get("D2_OUT") or os.path.join(WORK, "D2-项目总结报告.docx")
# 学号属于个人信息，不写入公开仓库：仓库内的表格只列姓名/GitHub。
# 需要交平台的含学号版本时，用 D2_SID_FILE 指向仓库外的一个 JSON（{"姓名": "学号"}），
# 脚本会把学号列补回表格；仓库里不含任何学号数据。
SID_FILE = os.environ.get("D2_SID_FILE") or ""
SID = {}
if SID_FILE and os.path.exists(SID_FILE):
    with open(SID_FILE, encoding="utf-8") as f:
        SID = json.load(f)

INK = RGBColor(0x1F, 0x38, 0x64)
SONG = "宋体"
LATIN = "Times New Roman"
TEXT_W_CM = 15.5

doc = Document(TEMPLATE)

# 清空正文，保留 sectPr
body = doc.element.body
for child in list(body):
    if child.tag == qn("w:sectPr"):
        continue
    body.remove(child)

# 让 Word 打开时自动更新域（目录页码）
settings = doc.settings.element
if settings.find(qn("w:updateFields")) is None:
    uf = OxmlElement("w:updateFields")
    uf.set(qn("w:val"), "true")
    settings.append(uf)

# 页眉页脚：团队编号补 09
for para in doc.sections[0].header.paragraphs:
    for run in para.runs:
        if "＿＿＿＿" in run.text:
            run.text = run.text.replace("＿＿＿＿", "09")


def _run(p, text, size=12, bold=False, color=None, font=SONG, latin=LATIN):
    r = p.add_run(text)
    r.font.size = Pt(size)
    r.font.bold = bold
    if color is not None:
        r.font.color.rgb = color
    rpr = r._r.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rpr.append(rf)
    rf.set(qn("w:ascii"), latin)
    rf.set(qn("w:hAnsi"), latin)
    rf.set(qn("w:eastAsia"), font)
    return r


def body_p(text, indent=True, size=12, space_after=6, align=WD_ALIGN_PARAGRAPH.JUSTIFY, first_indent=True):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(0)
    pf.space_after = Pt(space_after)
    if first_indent:
        pf.first_line_indent = Pt(size * 2)
    p.alignment = align
    _run(p, text, size)
    return p


def bullet(text, size=12):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = 1.5
    pf.space_after = Pt(4)
    pf.left_indent = Pt(size * 2)
    pf.first_line_indent = Pt(0)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    _run(p, text, size)
    return p


def code_block(lines, size=10.5):
    for ln in lines:
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.line_spacing = 1.15
        pf.space_after = Pt(0)
        pf.left_indent = Pt(21)
        _run(p, ln, size, font="Consolas", latin="Consolas")


def h1(text, page_break=True):
    if page_break:
        doc.add_page_break()
    p = doc.add_paragraph(style="Heading 1")
    _run(p, text, 16, True, INK, font="黑体", latin="Arial")
    return p


def h2(text):
    p = doc.add_paragraph(style="Heading 2")
    _run(p, text, 14, True, INK, font="黑体", latin="Arial")
    return p


def h3(text):
    p = doc.add_paragraph(style="Heading 3")
    _run(p, text, 12, True, RGBColor(0x26, 0x26, 0x26), font="黑体", latin="Arial")
    return p


def caption(text, before=10, after=4):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = 1.25
    _run(p, text, 10.5)
    return p


def _set_tbl_borders(tbl):
    tblPr = tbl._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge, sz, color in (("top", "12", "1F3864"), ("bottom", "12", "1F3864"),
                            ("insideH", "4", "BFBFBF"), ("insideV", "4", "BFBFBF")):
        el = OxmlElement("w:" + edge)
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), sz)
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        borders.append(el)
    for edge in ("left", "right"):
        el = OxmlElement("w:" + edge)
        el.set(qn("w:val"), "none")
        el.set(qn("w:sz"), "0")
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), "FFFFFF")
        borders.append(el)
    tblPr.append(borders)
    jc = OxmlElement("w:jc")
    jc.set(qn("w:val"), "center")
    tblPr.append(jc)


def _shade(cell, color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color)
    tcPr.append(shd)


def table(headers, rows, widths, header=True, size=10.5, aligns=None):
    ncol = len(widths)
    tbl = doc.add_table(rows=0, cols=ncol)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    _set_tbl_borders(tbl)
    total = sum(widths)
    widths = [w / total * TEXT_W_CM for w in widths]

    def fill(values, is_header):
        tr = tbl.add_row()
        tr.height = Cm(0.62)
        for i, val in enumerate(values):
            cell = tr.cells[i]
            cell.width = Cm(widths[i])
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.1
            if is_header:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            elif aligns and aligns[i] == "c":
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            elif aligns and aligns[i] == "r":
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            _run(p, str(val), size, bold=is_header)
            if is_header:
                _shade(cell, "DCE4F2")
        # 表头行重复
        if is_header:
            trPr = tr._tr.get_or_add_trPr()
            th = OxmlElement("w:tblHeader")
            trPr.append(th)

    if header:
        fill(headers, True)
    for r in rows:
        fill(r, False)
    # 表格后留白
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    _run(p, "", 6)
    return tbl


def figure(path, caption_text, max_w=TEXT_W_CM, max_h=15.0):
    im = Image.open(path)
    w_cm = max_w
    h_cm = w_cm * im.size[1] / im.size[0]
    if h_cm > max_h:
        h_cm = max_h
        w_cm = h_cm * im.size[0] / im.size[1]
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(path, width=Cm(w_cm))
    caption(caption_text, before=0, after=10)


def kv_table(pairs, widths=(2.0, 4.2), size=10.5):
    tbl = doc.add_table(rows=0, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    _set_tbl_borders(tbl)
    total = sum(widths)
    for k, v in pairs:
        tr = tbl.add_row()
        tr.height = Cm(0.66)
        for i, val in enumerate((k, v)):
            cell = tr.cells[i]
            cell.width = Cm(widths[i] / total * TEXT_W_CM)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.15
            _run(p, val, size, bold=(i == 0))
            if i == 0:
                _shade(cell, "F3F6FB")
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    _run(p, "", 6)


# ---------------------------------------------------------------- 封面
for txt, sz, bold, color, gap in (
    ("《软件工程》课程团队项目", 14, False, None, 30),
    ("项目总结报告", 30, True, INK, 4),
    ("PROJECT SUMMARY REPORT", 12, False, RGBColor(0x55, 0x60, 0x74), 40),
):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0 if txt != "《软件工程》课程团队项目" else 24)
    p.paragraph_format.space_after = Pt(gap)
    _run(p, txt, sz, bold, color, font="黑体" if bold else SONG, latin="Arial")

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(2)
_run(p, "CampusOverflow", 40, True, INK, font="Microsoft YaHei", latin="Microsoft YaHei")
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(46)
_run(p, "校园问答平台", 22, False, RGBColor(0x55, 0x60, 0x74), font="Microsoft YaHei", latin="Microsoft YaHei")

kv_table([
    ("团队编号", "09"),
    ("团队名称", "CampusOverflow"),
    ("指导教师", "胡春阳"),
    ("专业班级", "计科 2412"),
    ("仓库地址", "https://github.com/hbuas-se-2026fall/cs2412-team09-campus-overflow"),
    ("版本标签", "v1.0-final"),
    ("提交日期", "2026 年 12 月 13 日"),
], widths=(2.0, 5.6))

# ---------------------------------------------------------------- 文档信息
doc.add_page_break()
p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(8)
_run(p, "文档信息", 16, True, INK, font="黑体", latin="Arial")
p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(6)
_run(p, "团队成员", 12, True)
MEMBERS = [["1", "邓博文", "PO（产品负责人）", "H-Canopy", "需求与验收口径；Q&A 采纳与投票"],
           ["2", "陈宇亨", "Scrum Master", "1311948", "过程与评审纪律；悬赏、排行榜、容器化与部署"],
           ["3", "黄嘉胜", "开发者", "huangjiasheng567", "Q&A 提问与浏览；范围声明与材料归档"],
           ["4", "涂齐辉", "开发者", "xing-ding", "教师认证、@ 提及、课程成员与角色"],
           ["5", "涂文昊", "开发者 / QA", "Twh743", "中文检索、通知、移动端适配、测试与覆盖率"]]
if SID:
    table(["序号", "学号", "姓名", "Scrum 角色", "GitHub 账号", "主要负责模块"],
          [[r[0], SID.get(r[1], "—")] + r[1:] for r in MEMBERS],
          widths=[1.0, 2.6, 1.8, 2.35, 3.3, 3.95], aligns=["c", "c", "c", "l", "l", "l"])
else:
    table(["序号", "姓名", "Scrum 角色", "GitHub 账号", "主要负责模块"],
          MEMBERS,
          widths=[1.0, 1.8, 2.5, 3.4, 4.3], aligns=["c", "c", "l", "l", "l"])

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(10)
p.paragraph_format.space_after = Pt(6)
_run(p, "修订记录", 12, True)
table(["版本", "日期", "修订内容", "修订人"],
      [["v0.1", "2026-12-09", "完成初稿，组内评审后归档", "黄嘉胜"],
       ["v1.0", "2026-12-13", "按模板 B 重排章节；补齐封面信息、功能完成情况、过程改进、初始版本集成、代码质量、缺陷分级、成员收获七处缺口；同步 D4 的端到端 10 轮实测数据", "黄嘉胜"]],
      widths=[1.1, 2.0, 8.4, 1.6], aligns=["c", "c", "l", "c"])

# ---------------------------------------------------------------- 目录
doc.add_page_break()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(12)
_run(p, "目　　录", 18, True, INK, font="黑体", latin="Arial")

tp = doc.add_paragraph()

r = tp.add_run()
_r1 = OxmlElement("w:fldChar")
_r1.set(qn("w:fldCharType"), "begin")
r._r.append(_r1)

r = tp.add_run()
_it = OxmlElement("w:instrText")
_it.set(qn("xml:space"), "preserve")
_it.text = r'TOC \o "1-3" \h \z \u'
r._r.append(_it)

r = tp.add_run()
_r2 = OxmlElement("w:fldChar")
_r2.set(qn("w:fldCharType"), "separate")
r._r.append(_r2)

r = tp.add_run("目录将在导出时更新")
r.font.size = Pt(10.5)

r = tp.add_run()
_r3 = OxmlElement("w:fldChar")
_r3.set(qn("w:fldCharType"), "end")
r._r.append(_r3)

# ---------------------------------------------------------------- 1 项目概述
h1("1　项目概述")
h2("1.1　产品愿景")
body_p("CampusOverflow 为本校学生与教师提供按课程和技术标签组织的问答社区，让课程问题能被检索、被沉淀、被沉淀下来的答案重复使用，而不是每学期在群聊里重新问一遍。")
body_p("与群聊和文档相比，差别在三点：问题归属到课程，权限和归属清楚；答案可以被提问者采纳、被教师认证，有用的回答会浮到前面；采纳、认证、投票都进声誉账本，贡献被记录而不是被忽略。")

h2("1.2　目标用户与使用场景")
body_p("产品的用户分五类，权限按课程成员角色授予。表 1-1 列出各角色的典型场景。")
caption("表 1-1　用户角色与典型使用场景")
table(["用户角色", "描述", "典型使用场景"],
      [["学生（提问者）", "已加入课程的学生，可以发布问题、采纳答案、发起悬赏", "课后把卡住的题目发到课程下，打上“数据结构”“红黑树”标签，等同学回答后采纳最清楚的一条"],
       ["学生（回答者）", "同一批学生，回答他人问题、投票、评论并 @ 同学", "在问题详情页写回答，被采纳后声誉 +15，收到通知"],
       ["教师", "课程的创建者，可以认证优质回答、管理课程成员", "把一条讲得好的回答打上“教师认证”，该回答获得徽章，学生收到通知"],
       ["助教", "教师指派的课程协助者，可退课、移除成员", "清理误入课程的外部账号；角色修改仍需教师或管理员操作"],
       ["管理员", "平台级账号，负责用户核验与账本对账", "核验教师身份；查看声誉账本与账户余额的对账结果（只读）"]],
      widths=[3.2, 4.2, 8.1])

h2("1.3　功能完成情况")
body_p("按任务书规定的模块逐项核对，状态分“完成 / 部分完成 / 未完成”，负责人对应用户故事见第 3 章。部分完成与未完成的模块在第 8 章说明原因。")
caption("表 1-2　功能模块完成情况")
table(["功能模块", "类型", "状态", "负责人", "对应用户故事"],
      [["用户注册与登录（初始版本）", "已提供", "完成", "① 黄嘉胜", "初始版本模块，本项目做了安全加固"],
       ["问题发布、编辑与删除", "必做", "完成", "① 黄嘉胜", "US-02"],
       ["回答与评论", "必做", "完成", "① 黄嘉胜 / ③ 涂齐辉", "US-03、US-08"],
       ["标签与分类浏览", "必做", "完成", "① 黄嘉胜", "US-01"],
       ["搜索", "必做", "完成", "④ 涂文昊", "US-07"],
       ["个人主页与通知", "必做", "完成", "④ 涂文昊", "US-11"],
       ["投票", "必做", "完成", "② 邓博文", "US-05"],
       ["采纳答案", "必做", "完成", "② 邓博文", "US-04"],
       ["声望积分", "必做", "完成", "② 邓博文 / ⑤ 陈宇亨", "US-10"],
       ["教师认证（选做）", "选做", "完成", "③ 涂齐辉", "US-06"],
       ["悬赏与排行榜（选做）", "选做", "完成", "⑤ 陈宇亨", "US-09、US-10"],
       ["课程成员与角色（选做）", "选做", "部分完成", "③ 涂齐辉", "US-13"],
       ["管理员封禁违规用户（选做）", "选做", "未完成", "—", "US-12（标记 wont）"],
       ["手机端适配（超出要求）", "—", "完成", "④ 涂文昊", "US-14"]],
      widths=[5.0, 1.4, 1.4, 3.2, 4.5], aligns=["l", "c", "c", "l", "l"])

# ---------------------------------------------------------------- 2 团队组织
h1("2　团队组织与开发过程")
h2("2.1　角色分工")
body_p("全组 5 人，PO 与 Scrum Master 由固定成员担任，没有按 Sprint 轮值。原因写在章程修订记录里：5 人规模下轮值带来的交接成本高于收益，但评审必须是“非作者”，这条没有让步空间。各 Sprint 的分工见表 2-1。")
caption("表 2-1　各 Sprint 角色分工")
table(["Sprint", "产品负责人（PO）", "Scrum Master", "开发者"],
      [["Sprint 0", "邓博文", "陈宇亨", "黄嘉胜、涂齐辉、涂文昊"],
       ["Sprint 1", "邓博文", "陈宇亨", "黄嘉胜、涂齐辉、涂文昊"],
       ["Sprint 2", "邓博文", "陈宇亨", "黄嘉胜、涂齐辉、涂文昊"],
       ["Sprint 3", "邓博文", "陈宇亨", "黄嘉胜、涂齐辉、涂文昊"],
       ["Sprint 4", "邓博文", "陈宇亨", "黄嘉胜、涂齐辉、涂文昊"]],
      widths=[1.8, 3.4, 3.2, 7.1], aligns=["c", "c", "c", "l"])

h2("2.2　迭代总览")
body_p("课程指导书把 15 周划分为若干阶段，本组按 W1–W15 组织迭代，周期长度并不统一（12 天到 4 周不等）。这是执行现实，不为凑模板形状而编造起止日期。各 Sprint 的目标与故事点见表 2-2。")
caption("表 2-2　迭代总览")
table(["Sprint", "起止日期", "Sprint 目标", "计划故事点", "完成故事点", "完成率"],
      [["Sprint 0", "W1–W2（2026-10-22 起）", "立项、架构骨架、CI 打通", "12", "12", "100%"],
       ["Sprint 1", "W3–W6", "问答核心：提问、浏览、搜索基础", "52", "52", "100%"],
       ["Sprint 2", "W7–W10", "采纳、投票、教师认证", "26", "26", "100%"],
       ["Sprint 3", "W11–W13", "搜索、@ 提及、悬赏、排行榜、通知", "27", "27", "100%"],
       ["Sprint 4", "W14–W15", "部署、监控、文档与答辩材料", "18", "11", "61.1%"],
       ["合计", "—", "—", "123", "116", "94.3%"]],
      widths=[1.8, 3.8, 4.6, 1.8, 1.7, 1.8], aligns=["c", "c", "l", "c", "c", "c"])
body_p("Sprint 4 未完成的 7 点集中在“演示视频与交付核对”。这一阶段的处理方式是把剩余点数转成文档与部署收尾，而不是继续追加功能——功能冻结之后就只修缺陷，对应第 8 章的遗留问题清单。")
figure(os.path.join(REPO, "D3-agile", "burndown", "burndown-sprint-0.png").replace("sprint-0", "sprint-0") if False else os.path.join(WORK, "fig-2-1-burndown.png"),
       "图 2-1　Sprint 0–4 燃尽图（横轴为工作日，虚线为理想线；原始文件见 D3-agile/burndown/）", max_w=TEXT_W_CM, max_h=9.0)

h2("2.3　过程改进")
body_p("回顾会提过的问题不止两条，这里只列两条真正改掉、并且能用数据核对落实结果的。")
caption("表 2-3　回顾会改进行动及落实情况")
table(["序号", "发现的问题", "改进行动", "落实 Sprint", "效果（数据可核对）"],
      [["1", "章程写“按环评审 ①→②→③→④→⑤→①”，实际并未执行：⑤ 的两个 PR 只有 ① 批过", "删掉“环形”表述，改为可执行的规则：合并前至少 1 名非作者且有写权限的成员 Approve，评审必须读 Files changed 并跑通相关测试", "Sprint 3",
        "截至 2026-12-13，已合并 PR 73 个、评审 69 次；无一个 PR 由作者本人批准"],
       ["2", "同一个指标在质量报告、README、个人总结里写出三个不同数字，无人回头核对（465/602 与 480/616 分母不同）", "每个指标只允许一个权威出处，其它位置引用必须带版本、提交与采集日期；历史快照保留不删", "Sprint 3",
        "130 个单元测试可逐项验算（122→123→129→130）；77.9% 只保留一个口径，旧值加注“历史快照”"]],
      widths=[0.8, 4.2, 4.6, 1.4, 4.5], aligns=["c", "l", "l", "c", "l"])

# ---------------------------------------------------------------- 3 需求
h1("3　需求分析")
h2("3.1　用户故事地图")
body_p("横向按用户活动排列，纵向按发布优先级排列。一张图看下来，用户的一条完整路径是“找答案 → 提问 → 作答 → 互动 → 沉淀”，这五个活动正好对应四个限界上下文加平台层能力，这是后面模块切分的依据。")
caption("表 3-1　用户故事地图（按用户活动分层）")
table(["用户活动", "包含的用户故事", "发布优先级"],
      [["找答案", "US-01 按课程与标签浏览；US-07 中文关键词检索与相关问题推荐", "第一优先级"],
       ["提问", "US-02 写标题正文并打 1–5 个标签、关联课程；US-09 发起悬赏", "第一优先级"],
       ["作答", "US-03 提交回答；US-06 教师认证；US-04 提问者采纳；US-10 声誉、徽章与排行榜", "第一、第二优先级"],
       ["互动", "US-05 投票；US-08 评论与 @ 提及；US-11 通知中心", "第二优先级"],
       ["沉淀", "US-10 声誉账本与榜单；US-13 课程成员与角色；US-12 管理员封禁（不做）", "第二、第三优先级"]],
      widths=[2.2, 10.0, 3.2], aligns=["c", "l", "c"])

h2("3.2　核心用户故事与验收标准")
body_p("验收标准以 Given-When-Then 写成 `.feature` 文件，与代码同仓版本化（`docs/backlog/stories/`）。表 3-2 摘 6 条，覆盖主链路与最容易出错的三类边界：重复操作、越权、自我操作。")
caption("表 3-2　核心用户故事与验收标准")
table(["编号", "用户故事", "验收标准（Given-When-Then）", "优先级", "故事点"],
      [["US-04", "作为提问者，我想采纳一个答案，以便告诉后来者哪个方案有效", "Given 问题 Q1 由李四发布且尚未采纳，Q1 下有张三的回答 A1；When 李四采纳 A1；Then Q1 的 acceptedAnswerId 变为 A1，张三声誉 +15，张三收到通知", "Must", "3"],
       ["US-04", "作为提问者，我不希望答案被反复改选", "Given Q1 已采纳 A1；When 李四再采纳 A2；Then 返回 409，错误码 QA-2002，数据不变", "Must", "—"],
       ["US-04", "作为旁观者，我不能替别人采纳", "Given Q1 的提问者是李四；When 赵六尝试采纳 A1；Then 返回 403，错误码 QA-3001", "Must", "—"],
       ["US-03", "作为提问者，我不能自己回答自己的问题", "Given 李四发布了 Q1；When 李四在 Q1 下提交回答；Then 请求被拒（QA-1017），前端不渲染“写回答”入口", "Must", "—"],
       ["US-07", "作为学生，我想用中文关键词搜索", "Given 库中存在标题含“红黑树”的问题；When 输入“红黑树”搜索；Then 该问题出现在结果列表（MySQL ngram 分词，ngram_token_size=2）", "Must", "8"],
       ["US-08", "作为学生，我想在评论里 @ 同学", "Given 评论正文含 @小红；When 评论提交成功；Then 小红收到一条提及通知；重复 @ 同一人不产生多条重复通知", "Should", "5"]],
      widths=[1.2, 4.2, 7.2, 1.5, 1.4], aligns=["c", "l", "l", "c", "c"])

h2("3.3　非功能需求")
body_p("每条非功能需求都给出可度量指标和验证方法，不用“运行流畅”“体验良好”这类无法检验的表述。未做验证的条目直接标为“未验证”，不拿目标值当结果。")
caption("表 3-3　非功能需求")
table(["编号", "类别", "需求描述", "度量指标", "验证方法"],
      [["NFR-01", "可测试性", "领域层单元测试覆盖率不低于 70%，低于则构建失败", "JaCoCo 行覆盖率 ≥ 0.70（四个 domain 模块各自判定）", "`mvn verify` 中的 jacoco check 目标；2026-12-03 实测 77.9%（480/616）"],
       ["NFR-02", "架构约束", "分层与上下文边界可自动验证，不依赖人工约定", "8 条 ArchUnit 规则全部通过", "`ArchitectureTest` 在 CI 的 backend job 中执行，违反即失败"],
       ["NFR-03", "安全", "口令不可逆存储，会话不能被脚本读取", "口令 BCrypt 哈希；会话 Cookie 带 HttpOnly 与 SameSite=Lax", "`UserTest`、E2E 注册登录旅程；浏览器检查 document.cookie 不含会话"],
       ["NFR-04", "安全", "邮箱等敏感字段落库加密", "AES-256-GCM，密钥由 CO_FIELD_KEY 注入", "生产未注入密钥时启动失败（快速失败）；集成测试校验密文"],
       ["NFR-05", "安全", "登录暴力破解防护，Redis 故障不得放行", "60 秒窗口内 5 次失败即拦截；Redis 不可用时 fail-closed", "`RedisLoginThrottleTest` 7 个用例，含 failsClosedByDefaultWhenRedisIsDown"],
       ["NFR-06", "一致性", "跨上下文数据最终一致且可幂等重放", "同一事件重复投递不产生重复账", "`processed_event` 幂等表 + 业务唯一键；重放测试逐消费者验证"],
       ["NFR-07", "性能", "问题列表与详情接口在常规负载下响应及时", "目标 200 并发、P95 < 500 ms", "**未验证**：本轮未做压测，只有目标值，不作为已完成指标"]],
      widths=[1.2, 1.3, 4.2, 4.3, 4.5], aligns=["c", "c", "l", "l", "l"])

# ---------------------------------------------------------------- 4 设计
h1("4　系统设计")
h2("4.1　总体架构")
body_p("一个可部署进程，内部按 4 个限界上下文切分，每个上下文再分 5 层，共 27 个 Maven 模块。依赖方向由外向内：interfaces 依赖 application，application 依赖 domain，domain 不依赖任何框架。")
figure(os.path.join(WORK, "fig-4-1-arch.png"), "图 4-1　系统总体架构与分层依赖", max_w=10.5, max_h=16.0)
body_p("不做微服务的理由写在 ADR-001 里：5 个人 8 周，服务发现、链路追踪、分布式事务的运维成本远大于收益。但拆分边界留着——跨上下文只允许依赖对方的 `*-api` 包，一旦将来真要拆，边界是现成的。")
caption("表 4-1　技术选型")
table(["层次", "技术", "版本", "选型理由"],
      [["前端", "React + TypeScript + Vite", "React 18 / Vite 5", "类型检查能在构建期挡住权限位与接口字段的错用；Vite 代理让前后端同源，Cookie 与 CSRF 才能正常工作"],
       ["后端", "Java + Spring Boot + Spring Data JPA", "JDK 21 / Spring Boot 3.x", "课程要求 Java；领域层零框架依赖（ADR-008），Spring 只出现在 infrastructure"],
       ["数据库", "MySQL（FULLTEXT ngram）+ Redis", "MySQL 8.0 / Redis 7", "ngram 全文索引省掉 Elasticsearch（ADR-005）；Redis 承担会话与登录限流"],
       ["测试", "JUnit 5、Mockito、MockMvc、Testcontainers、ArchUnit、JaCoCo、Playwright", "—", "三层测试各用其工具；架构规则写成测试才能进 CI"],
       ["构建与部署", "Maven 多模块、GitHub Actions、Docker Compose、Prometheus + Grafana", "—", "一条命令起全栈；CI 与本地用同一份 compose 配置"]],
      widths=[1.6, 4.6, 2.8, 6.5])

h2("4.2　与初始版本的集成")
body_p("教师提供的初始框架（提交 `7e149e9`）已经包含用户、注册登录、安全配置与发件箱骨架，本组在这个骨架上扩展，没有推倒重来：用户聚合、UserJpaEntity、SecurityConfig、CSRF 过滤器、GlobalExceptionHandler、ArchitectureTest 都沿用原文件，改动集中在三处——把注册登录的业务规则搬进领域层、把限流与字段加密补上、把课程与成员角色加进 Identity 上下文。")
caption("表 4-2　初始版本组件的复用与修改")
table(["初始版本组件", "复用方式", "本团队的修改", "回归验证（相关测试）"],
      [["用户实体与数据表（id_user）", "扩展", "保留字段语义，新增 status、email 密文列与审计字段；迁移脚本 `V202609010100__identity_init.sql` 与后续增量迁移", "`UserTest`（聚合不变式）、`CampusOverflowFlowIT` 注册后能登录"],
       ["注册与登录接口", "修改", "路径统一到 `/api/v1/auth/login`、`/api/v1/auth/register`；口令校验下沉到 `UserRegistrationService` 与 `PasswordPolicy`", "`CampusOverflowFlowIT`、E2E `registration-and-session.spec.ts`"],
       ["认证与鉴权机制", "修改", "保留 Spring Security 与 CSRF 双提交，新增 RedisLoginThrottle（60 秒 5 次）与字段级 AES-GCM 加密；会话存 Redis", "`RedisLoginThrottleTest` 7 个用例，含 Redis 故障 fail-closed"],
       ["原有测试用例（ArchitectureTest）", "直接复用", "规则从原有分层断言保留，未放宽任何一条；新增表前缀与 api 包依赖断言", "CI backend job 每次执行，8 条规则全绿"]],
      widths=[3.4, 1.4, 6.0, 4.7], aligns=["l", "c", "l", "l"])
body_p("证明“原有功能未被破坏”的方式不是口头承诺：注册登录的主链路既有后端集成测试（`CampusOverflowFlowIT` 用真实 MySQL 与 Redis 走一遍注册→登录→取当前身份），也有浏览器端到端用例（注册新账号后能进入个人主页、刷新后会话仍在）。两条都进 CI 或在演示前手工跑过，结果见第 6 章。")

h2("4.3　领域模型与数据库设计")
body_p("19 张表按上下文前缀隔离数据所有权：`id_`、`qa_`、`rep_`、`dis_`，平台表无前缀。跨上下文不建物理外键，只存 id 并加注释，避免把两个上下文的表结构焊死。")
figure(os.path.join(REPO, "D2-figures", "fig-4-1-er.png"), "图 4-2　数据库逻辑关系（19 张表按上下文前缀分簇；逻辑关系，非物理外键）", max_w=TEXT_W_CM, max_h=10.0)
caption("表 4-3　核心数据表")
table(["表名", "说明", "主要字段", "索引与约束"],
      [["id_user", "用户（初始版本扩展）", "id、username、password_hash、email_cipher、status", "username 唯一；口令 BCrypt；邮箱密文"],
       ["id_course / id_course_member", "课程与课程成员角色", "course_code、name、term；user_id、course_id、role", "course_code 唯一；成员 (course_id, user_id) 唯一"],
       ["qa_question", "问题", "title、body、course_id、author_id、accepted_answer_id、version、deleted_at", "标题 10–150 字；accepted_answer_id 单值；version 乐观锁；deleted_at 软删除"],
       ["qa_answer", "回答", "question_id、body、author_id、endorsed_at、deleted_at", "正文 10–5000 字；认证标记只置一次"],
       ["qa_vote", "投票记录", "target_type、target_id、user_id、value", "(target_type, target_id, user_id) 唯一；不能自投"],
       ["qa_tag / qa_question_tag", "标签字典与问题-标签关联", "name（归一化）；question_id、tag", "复合主键 (question_id, tag)；每问题 1–5 个"],
       ["outbox_event / processed_event", "事务性发件箱与消费幂等", "event_id、payload、attempts；event_id + consumer", "event_id 唯一；幂等表主键含消费者"],
       ["rep_ledger / rep_account", "声誉账本与账户余额", "event_id、user_id、reason、delta；balance", "业务唯一键 (event_id, user_id, reason)"],
       ["dis_search_doc", "检索文档", "question_id、title、plain_text", "FULLTEXT WITH PARSER ngram"]],
      widths=[3.4, 3.6, 4.8, 3.7], aligns=["l", "l", "l", "l"])

h2("4.4　接口设计")
body_p("REST 统一前缀 `/api/v1`，共 14 个控制器。成功响应直接返回资源或 201 加 id；错误响应采用 RFC 9457 Problem Details，并在扩展字段里带稳定的业务错误码 `code`，前端按错误码分支而不是按文案匹配。完整契约以运行时 Swagger UI（`/swagger-ui.html`，OpenAPI JSON 在 `/v3/api-docs`）为准，文档不手工维护参数细节。")
body_p("错误响应体示例（ProblemDetail）：")
code_block(['{ "type": "about:blank", "title": "Conflict", "status": 409,',
            '  "detail": "问题已采纳，不能重复采纳", "code": "QA-2002",',
            '  "instance": "/api/v1/questions/17/accepted-answer" }'])
caption("表 4-4　错误码（节选，完整定义见 `GlobalExceptionHandler` 与领域异常）")
table(["错误码", "HTTP 状态码", "含义", "典型场景"],
      [["QA-1002", "400", "正文长度不合规", "问题正文少于 10 字或超过 2000 字"],
       ["QA-1005", "400", "标签数量不合规", "提交 0 个或 6 个标签"],
       ["QA-1015", "400", "不能给自己的内容投票", "作者给自己的问题点赞"],
       ["QA-1017", "400", "不能回答自己的问题", "提问者提交回答"],
       ["QA-2002", "409", "不能重复采纳", "已采纳的问题再次采纳"],
       ["QA-3001", "403", "无权采纳", "非提问者调用采纳接口"],
       ["AUTH-401", "401", "未登录或会话失效", "会话过期后访问写接口"],
       ["AUTH-429", "429", "登录失败次数超限", "60 秒内第 6 次错误口令"],
       ["SYS-409-CONCURRENT", "409", "乐观锁冲突", "两人同时编辑同一问题"],
       ["SYS-500", "500", "服务器内部错误", "未预期异常，日志留堆栈"]],
      widths=[3.4, 1.8, 3.4, 6.9], aligns=["c", "c", "l", "l"])
caption("表 4-5　核心接口清单（节选）")
table(["方法", "路径", "说明", "是否需要登录"],
      [["POST", "/api/v1/auth/login", "登录，成功后携带会话 Cookie", "否"],
       ["GET", "/api/v1/auth/me", "取当前身份与权限位", "是"],
       ["GET", "/api/v1/questions", "问题列表（按课程、标签筛选，分页）", "否"],
       ["POST", "/api/v1/questions", "发布问题，返回 201 与问题 id", "是"],
       ["POST", "/api/v1/questions/{questionId}/answers", "提交回答", "是"],
       ["PUT", "/api/v1/questions/{questionId}/accepted-answer", "采纳答案，返回 204", "是"],
       ["GET", "/api/v1/search/questions", "中文全文检索", "否"],
       ["GET", "/api/v1/notifications/unread-count", "未读通知数", "是"],
       ["POST", "/api/v1/questions/{questionId}/bounty", "发起悬赏", "是"],
       ["GET", "/api/v1/leaderboard", "声誉排行榜", "否"]],
      widths=[1.3, 8.0, 4.4, 1.8], aligns=["c", "l", "l", "c"])

h2("4.5　关键流程时序图")
body_p("两个关键流程都按“同事务写业务与事件、异步投递消费”的方式画，图 4-3 与 4-4 是采纳，图 4-5 与 4-6 是提问。")
figure(os.path.join(REPO, "D2-figures", "fig-4-2-accept-request.png"), "图 4-3　采纳答案（一）：业务变更与事件写入同一个本地事务，接口返回 204", max_w=TEXT_W_CM, max_h=9.0)
figure(os.path.join(REPO, "D2-figures", "fig-4-3-accept-dispatch.png"), "图 4-4　采纳答案（二）：发件箱中继投递，声誉记账与通知各自消费", max_w=TEXT_W_CM, max_h=9.0)
figure(os.path.join(REPO, "D2-figures", "fig-4-4-post-request.png"), "图 4-5　发布问题：问题、标签与事件在同一事务内写入，接口返回 201", max_w=TEXT_W_CM, max_h=9.0)
figure(os.path.join(REPO, "D2-figures", "fig-4-5-search-project.png"), "图 4-6　提问事件投递：搜索索引投影，201 返回时索引可尚未更新", max_w=TEXT_W_CM, max_h=9.0)
body_p("失败语义写清楚：发件箱写失败则整个业务事务回滚；投递失败由重试与幂等表兜底，消费者重复收到同一 eventId 不会重复记账。中继参数为轮询 500 ms、批量 100、最多重试 10 次、租约 30 秒。")

h2("4.6　架构决策记录（ADR）")
body_p("10 条 ADR 存放于 `docs/adr/`，下面两条最影响后续所有设计。每张表都写清代价，不写“优点是……缺点是……但总体可控”这种没有信息的结论。")
caption("表 4-6　ADR-001 模块化单体")
table(["项目", "内容"],
      [["标题", "ADR-001　采用模块化单体，而非微服务"],
       ["状态", "已采纳（2026-10-22）"],
       ["背景", "5 人团队、15 周、要交付 14 条用户故事与三层测试。团队里没有人有生产级微服务运维经验"],
       ["备选方案", "① 单模块分层（最简单，但边界会腐化）；② 微服务按上下文拆 4 个服务；③ 模块化单体：一个进程，Maven 多模块强制边界"],
       ["决定", "选 ③。27 个模块，跨上下文只依赖 `*-api`，ArchUnit 8 条规则在 CI 中强制"],
       ["后果", "边界可执行、部署简单、事务只需本地事务；代价是不能按上下文独立扩缩容，且新增一个跨上下文调用要多写一个 api 接口，比直接注入慢"]],
      widths=[1.8, 13.7])
caption("表 4-7　ADR-002 事务性发件箱")
table(["项目", "内容"],
      [["标题", "ADR-002　跨上下文通信用事务性发件箱做最终一致"],
       ["状态", "已采纳（2026-11-05）"],
       ["背景", "采纳答案要同时改 Q&A 状态、记声誉、发通知。直接在一个事务里调三个上下文会让边界消失；先提交业务再发事件则可能“库改了但事件丢了”"],
       ["备选方案", "① 一个事务里跨上下文直接调用；② 提交后同步调下游（双写）；③ 业务与事件同事务写 outbox，异步投递"],
       ["决定", "选 ③。`outbox_event` 与业务同事务；中继轮询 500 ms、批量 100、重试 10 次；消费端用 `processed_event` 与业务唯一键双重幂等"],
       ["后果", "不会丢事件，也不会重复记账；代价是最终一致——采纳成功后声誉可能在几十毫秒后才变，且每个消费者都必须写幂等逻辑，漏写不会立刻报错，只会在生产重复结算"]],
      widths=[1.8, 13.7])

# ---------------------------------------------------------------- 5 实现
h1("5　实现说明")
h2("5.1　代码结构与分层")
body_p("后端按上下文切模块，每个上下文内部再分五层；前端按页面、组件、接口、状态分目录。依赖方向单向：上层可以调下层，下层不认识上层。")
code_block(["backend/",
            "  co-identity / co-qa / co-reputation / co-discovery /   # 四个限界上下文",
            "    co-<ctx>-api/            上下文间契约：查询接口与事件定义（只依赖 JDK）",
            "    co-<ctx>-interfaces/     REST 控制器、参数校验、DTO",
            "    co-<ctx>-application/    用例编排、事务边界、端口调用",
            "    co-<ctx>-domain/         聚合与业务规则（零框架依赖，纯 Java）",
            "    co-<ctx>-infrastructure/ JPA 实体、仓储适配、Redis/JDBC 实现",
            "  co-bootstrap/              启动、安全、发件箱中继、演示数据",
            "frontend/src/",
            "  pages/  components/  api/  stores/  types/"])
caption("表 5-1　分层职责")
table(["层", "包或目录", "职责", "禁止事项"],
      [["表示层", "`*-interfaces`", "接收请求、参数校验、把领域异常翻译成 ProblemDetail", "不写业务判断，不直接访问数据库"],
       ["业务层", "`*-application`", "用例编排、事务边界、调用端口与事件发布", "不出现 JPA 注解，不拼 SQL"],
       ["领域层", "`*-domain`", "聚合、不变式、领域事件，纯 Java", "不导入 Spring（ArchUnit 强制），不依赖 infrastructure"],
       ["数据访问层", "`*-infrastructure`", "JPA 实体与仓储适配、Redis、JDBC 实现", "@Entity 只能出现在这里（ADR-008）"],
       ["前端", "`frontend/src`", "页面与组件、接口调用、权限位驱动的渲染", "不在组件里硬编码角色名，一律读权限位"]],
      widths=[1.4, 3.6, 6.2, 4.3], aligns=["c", "l", "l", "l"])

h2("5.2　关键实现")
h3("5.2.1　安全")
body_p("安全按“能出事的顺序”排：正文注入、越权、口令与字段泄露、暴力破解。每条都写实现位置与验证方式，不写“已做安全防护”这种无法核对的话。")
caption("表 5-2　安全风险与对策")
table(["风险", "对策", "实现位置", "验证测试"],
      [["XSS（问答正文）", "正文按 Markdown 渲染，白名单过滤标签；前端不使用 dangerouslySetInnerHTML 直接插入用户内容", "`MarkdownBody` 领域对象、前端渲染组件", "E2E 冒烟中提交含 `<script>` 的正文，断言脚本未执行"],
       ["SQL 注入", "全部查询走 JPA 与参数化 SQL；全文检索用 `MATCH ... AGAINST (?)` 绑定参数", "`*-infrastructure` 仓储适配", "仓储层单测与集成测试；无字符串拼接 SQL"],
       ["越权访问", "应用层校验“当前用户是否为提问者/作者”，权限位由后端返回驱动前端渲染", "`AnswerCommandService.accept` 等用例", "QA-3001 越权用例；`CampusOverflowFlowIT` 覆盖他人问题编辑"],
       ["密码存储", "BCrypt 哈希，登录失败不区分“用户不存在”与“口令错误”", "`PasswordHasher`", "`UserTest`；数据库抽查口令列为 BCrypt 串"],
       ["输入校验", "长度、数量、归属在领域对象构造时校验，错误码稳定", "`Guard`、各聚合构造", "`MarkdownBody`、`Tags` 的单测覆盖边界值"],
       ["会话被脚本读取", "会话 Cookie HttpOnly + SameSite=Lax；写请求带 CSRF 双提交令牌", "`SecurityConfig`、`SpaCsrfTokenRequestHandler`", "E2E：document.cookie 不含会话；缺 CSRF 令牌的写请求返回 403"]],
      widths=[2.8, 6.2, 3.4, 3.1], aligns=["l", "l", "l", "l"])

h3("5.2.2　性能")
body_p("性能上没有做压测，所以这里只写“已经做了什么”，不给优化前后的虚假对比。三条措施：列表接口一律分页，默认 20 条、上限 100，避免一次拉全表；高频查询列建索引（`qa_question(course_id, created_at)`、`qa_answer(question_id)`、`dis_search_doc` 的 ngram 全文索引）；热点列表走缓存，问题列表写入或采纳时失效对应 key。")
body_p("代价也要说明：缓存失效逻辑集中在 `QuestionCommandService` 与采纳用例里，新增写路径若忘记失效，会看到“改了但列表没变”，这类问题只能靠集成测试与人工验证发现。性能基线（200 并发、P95 < 500 ms）仍是目标值，第 8 章列为遗留问题。")

h2("5.3　代码质量")
body_p("静态检查的实际启用情况如下，未启用的工具直接写明“未启用”，不写成“已覆盖”。")
caption("表 5-3　静态检查结果")
table(["工具", "检查范围", "严重 / 一般告警数", "说明"],
      [["Checkstyle", "后端", "未启用", "后端用 ArchUnit（8 条架构规则）与编译期类型检查替代格式检查；这是取舍，不是已完成项"],
       ["ESLint", "前端", "0 error（CI 门禁通过）", "`.github/workflows/ci.yml` 的 frontend job 执行 `npm ci` → lint → typecheck → build，任一失败即红；warning 数未单独统计"],
       ["SonarQube / SonarLint", "全部代码", "Bug 0、Vulnerabilities 0", "只代表静态规则未命中，不等于系统没有缺陷（第 6.3 节的 11 个缺陷都逃过了静态扫描）"]],
      widths=[3.2, 2.2, 4.0, 6.1], aligns=["l", "c", "c", "l"])

# ---------------------------------------------------------------- 6 测试
h1("6　测试摘要")
body_p("本章只给摘要，完整用例、覆盖率明细与运行记录见测试报告（D4）与 `docs/defense/D4-coverage/`。覆盖率只统计团队新增代码，排除规则写在 D4 第 2 章：只对四个 domain 模块施加 70% 门禁，application、infrastructure、interfaces 为薄封装，不纳入门禁。")
h2("6.1　测试概况")
caption("表 6-1　测试概况")
table(["层次", "工具", "用例数", "通过率", "行覆盖率", "分支覆盖率"],
      [["单元测试", "JUnit 5 + Mockito（Surefire）", "130（24 个测试类）", "100%（0 失败 0 跳过）", "领域层 77.9%（480/616）", "未单独采集"],
       ["集成测试", "MockMvc + Testcontainers（Failsafe）", "3", "100%（CI 与 ① 本机均通过）", "—", "—"],
       ["架构测试", "ArchUnit", "8 条规则", "100%", "—", "—"],
       ["端到端测试", "Playwright", "5", "100%（连续 10 轮 × 5 条 = 50 次，0 失败）", "—", "—"]],
      widths=[2.0, 4.4, 2.6, 4.2, 3.0, 2.2], aligns=["c", "l", "c", "c", "c", "c"])
body_p("130 个单元测试可逐项验算：v1.2.0 的 122 → #49 自答拦截 +1 = 123 → #59 新增限流测试 6 个 = 129 → #62 新增 fail-closed 用例 1 个 = 130。复现命令：`JAVA_HOME=<JDK 21> mvn -B clean test -DskipITs jacoco:report`。")
caption("表 6-2　覆盖率（按模块，2026-12-03 采集于 v1.2.1 @ 108ad7d）")
table(["模块", "覆盖行 / 总行", "行覆盖率", "门禁"],
      [["co-qa-domain", "184 / 225", "81.8%", "≥ 70%"],
       ["co-discovery-domain", "70 / 89", "78.7%", "≥ 70%"],
       ["co-identity-domain", "110 / 142", "77.5%", "≥ 70%"],
       ["co-reputation-domain", "116 / 160", "72.5%", "≥ 70%"],
       ["领域层合计", "480 / 616", "77.9%", "四模块各自判定"]],
      widths=[5.4, 4.0, 3.2, 2.9], aligns=["l", "c", "c", "c"])

h2("6.2　缺陷统计")
body_p("本组未建独立缺陷库，缺陷以 PR 评审意见与修复提交体现。按模板 D 的四档分级，口径是“能不能让部署或演示直接起不来”，分级结果与 D4 第 6 章一致。")
caption("表 6-3　缺陷统计")
table(["严重级别", "发现数", "已修复", "遗留", "典型缺陷（Issue / PR 编号）"],
      [["致命", "3", "3", "0", "#3、#10、#11：让部署或演示直接起不来，没有绕过办法"],
       ["严重", "3", "3", "0", "#1、#2、#8：主流程能走，但白屏、可被爆破或门禁形同虚设"],
       ["一般", "4", "3", "1", "#4、#5、#6：对照用户故事有功能缺口，影响验收范围"],
       ["轻微", "1", "1", "0", "#9：只影响文档与代码一致性，不改也不影响运行"]],
      widths=[2.2, 1.6, 1.6, 1.4, 8.7], aligns=["c", "c", "c", "c", "l"])
body_p("代表性的三条修复：#49 提问者能回答自己的问题（领域规则缺失，应用层拦截 +1 测试）；#55 通知中心白屏（徽章通知 link 为 null，前后端各补一处判空）；#62 限流 fail-open 可被用来绕过暴力破解（默认值改 fail-closed，仅 dev 放行）。")

h2("6.3　持续集成")
body_p("workflow 文件为 `.github/workflows/ci.yml`，触发条件：push 到 main / develop / sprint/**，以及面向 main 与 develop 的 pull_request；同一分支有新提交时取消旧流水线（concurrency）。三个 job：backend（编译 → 单元测试 → ArchUnit → 覆盖率门禁 → 集成测试）、frontend（npm ci → lint → typecheck → build）、images（仅 main 构建镜像，PR 上为 skipped，不能记作通过）。")
body_p("按 GitHub Actions 记录统计（截至 2026-12-13）：最近 20 次运行中 19 次成功、1 次因同分支新推送被取消（cancelled，不计为失败）；main 分支历史 17 次运行中 14 次成功、3 次失败，失败集中在 v1.1 之前的早期提交（#32、#46、#47），与 Testcontainers 的 Docker API 版本协商有关，修复后 main 未再红过。PR 合并前要求 CI 通过，由评审人核对 Checks 后再点 Approve。")

# ---------------------------------------------------------------- 7 部署
h1("7　部署与运行")
h2("7.1　环境要求")
caption("表 7-1　运行环境要求")
table(["软件", "版本要求", "说明"],
      [["JDK", "21（必须）", "JDK 17 会报 class file version 65.0；JDK 25 因 Byte Buddy 版本不支持会污染测试结果"],
       ["Node.js", "20 或 22", "前端构建与 Playwright 使用；`npm ci` 按 lock 文件安装"],
       ["Docker 与 Docker Compose", "Docker 24+，Compose v2", "一键启动 MySQL、Redis、后端、前端、Prometheus、Grafana 六个服务；集成测试依赖 Docker"],
       ["数据库", "MySQL 8.0（ngram 分词）+ Redis 7", "compose 已内置，无需单独安装"]],
      widths=[3.6, 3.6, 8.3], aligns=["l", "l", "l"])

h2("7.2　一键启动步骤")
body_p("在干净环境中按以下步骤启动，评委可据此复现：")
code_block(["git clone https://github.com/hbuas-se-2026fall/cs2412-team09-campus-overflow.git",
            "cd cs2412-team09-campus-overflow",
            "git checkout v1.0-final",
            "docker compose -f deploy/docker-compose.yml up -d --build",
            "# 启动完成后，浏览器访问 http://localhost:8088"])
body_p("Spring profile 是演示前最容易翻车的一步：`application.yml` 默认激活 `dev`，演示数据 `DemoDataSeeder` 只在 `demo` profile 生效。本地用 Maven 直接起后端时必须同时给两个 profile（`-Dspring-boot.run.profiles=dev,demo`），否则系统能启动但库里没有账号，登录会失败。")

h2("7.3　测试账号")
caption("表 7-2　测试账号（密码均为 Campus2026）")
table(["角色", "用户名", "密码", "说明"],
      [["学生 A", "2023001", "Campus2026", "小明，已加入《数据结构》课程，有提问与采纳权限"],
       ["学生 B", "2023002", "Campus2026", "小红，用于回答与 @ 提及演示"],
       ["学生 C", "2023003", "Campus2026", "小刚，备用账号"],
       ["教师", "T2001", "Campus2026", "可认证优质回答、创建课程"],
       ["助教", "TA3001", "Campus2026", "可退课、移除成员；不能改角色"],
       ["管理员", "admin01", "Campus2026", "用户核验与声誉账本对账"]],
      widths=[2.2, 3.0, 3.0, 7.3], aligns=["c", "c", "c", "l"])

# ---------------------------------------------------------------- 8 总结
h1("8　总结与反思")
h2("8.1　目标达成情况")
body_p("对照表 1-2 的功能完成情况与表 3-3 的非功能需求逐项核对，达成情况如下。")
body_p("功能上，任务书 9 个必做模块全部完成，3 个选做模块完成 2 个、部分完成 1 个；US-12 管理员封禁明确不做。非功能上，覆盖率、架构约束、安全三项达成且有可执行证据；性能一项未做验证，只有目标值。")
body_p("需要如实说明的差距有两处：一是浏览器端到端测试没有接入 CI，只做成了手动触发的 workflow，长期不跑会随浏览器版本腐化；二是公网部署方案（`deploy/docker-compose.public.yml`）没有在真实服务器上跑通，CI 只验证镜像能构建，不启动 compose，因此“公网可访问”不作为已完成交付。")

h2("8.2　遗留问题与改进方向")
caption("表 8-1　遗留问题与改进方向")
table(["序号", "问题", "影响", "改进方向", "Issue"],
      [["1", "US-12 管理员封禁未实现", "违规内容只能软删除，缺封禁与审计闭环", "补封禁接口 + 审计日志，纳入管理员后台", "wont，见范围声明"],
       ["2", "US-13 助教不能改角色", "助教只能退课与移除成员", "按课程级权限位放开，补越权测试", "部分交付"],
       ["3", "前端没有单元测试", "组件逻辑只能靠 lint 与 E2E 兜底", "引入 Vitest 覆盖权限位渲染与表单校验", "待建"],
       ["4", "E2E 未进 CI", "回归依赖人工触发，容易腐化", "在 Actions 上加 compose-based job，先按 nightly 跑", "#70 起改进"],
       ["5", "未做性能压测", "P95 与容量只有目标值", "对搜索与详情页做基准测试，给出结论", "待建"],
       ["6", "公网部署未验证", "无法证明真实环境可运行", "在真实服务器跑通一次，留存地址与截图", "待建"]],
      widths=[1.1, 3.4, 3.9, 4.5, 2.4], aligns=["c", "l", "l", "l", "c"])

h2("8.3　成员个人收获")
body_p("每条限 150 字以内，写具体做了什么、踩了什么坑，避免“收获很大”这类空话。以下由 ① 按各人实际负责模块整理，本人确认后提交。")
caption("表 8-2　成员个人收获")
table(["成员", "个人收获（不超过 150 字）"],
      [["黄嘉胜（①）", "负责需求口径与 Q&A 提问浏览。最大的教训是“文档写的流程”和“实际发生的流程”是两件事：章程写的环形评审，实测根本没人执行，后来改成非作者 Approve 才真的落地。学会了用 git 命令和 Actions 记录核对数字，而不是信印象。"],
       ["邓博文（②）", "负责采纳、投票与过程记录。采纳要同时改状态、记声誉、发通知，最初想在一个事务里做完，结果边界全乱了；改成发件箱后必须给每个消费者写幂等，也第一次理解“至少一次投递”意味着什么。"],
       ["涂齐辉（③）", "负责教师认证、@ 提及与课程成员。做 E2E 连续 10 轮时才发现，跑一次绿说明不了稳定；把每轮耗时记下来、把判定标准事先写死，比事后解释有用得多。也踩过选择器选中隐藏元素的坑。"],
       ["涂文昊（④）", "负责中文检索、通知与测试口径。ngram 切 2 字，单字查询召回很差，这个限制只能写进报告而不是藏起来。另外统计数字必须标时点，同一指标三个数字那次，返工比一开始就统一口径贵得多。"],
       ["陈宇亨（⑤）", "负责悬赏、排行榜与容器化。公网 compose 的 Redis 健康检查没带密码，容器一直 unhealthy，却因为 CI 不启动 compose 而没人发现；这件事让我明白“构建通过”和“部署能跑”是两件事。"]],
      widths=[2.8, 12.4], aligns=["c", "l"])

# ---------------------------------------------------------------- 参考资料
h1("参考资料")
for i, ref in enumerate([
    "Spring 团队. Spring Boot Reference Documentation[EB/OL]. (2026)[2026-12-13]. https://docs.spring.io/spring-boot/.",
    "Oracle. MySQL 8.0 Reference Manual: Full-Text Search with ngram Parser[EB/OL]. [2026-12-13]. https://dev.mysql.com/doc/refman/8.0/en/fulltext-search-ngram.html.",
    "Microsoft. Playwright Documentation[EB/OL]. [2026-12-13]. https://playwright.dev/docs/intro.",
    "JaCoCo 项目组. JaCoCo Code Coverage Library Documentation[EB/OL]. [2026-12-13]. https://www.jacoco.org/jacoco/trunk/doc/.",
    "CampusOverflow 团队. 架构决策记录 ADR-001 ~ ADR-010[Z]. 内部文档, 仓库 docs/adr/, 2026.",
    "CampusOverflow 团队. 领域模型与事件目录[Z]. 内部文档, 仓库 docs/ddd/, 2026.",
], 1):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = 1.5
    pf.space_after = Pt(4)
    pf.left_indent = Pt(28)
    pf.first_line_indent = Pt(-28)
    _run(p, "[%d]\t%s" % (i, ref), 10.5)

# ---------------------------------------------------------------- 附录
h1("附录 A　术语表")
caption("表 A-1　术语表")
table(["术语", "解释"],
      [["限界上下文", "有明确边界与统一语言的业务子域；本项目为 Identity / Q&A / Reputation / Discovery"],
       ["聚合（Aggregate）", "一组必须一起保持一致的对象，外部只能通过聚合根访问；如 Question 与它的标签"],
       ["事务性发件箱", "业务数据与“待发事件”写在同一事务，再由中继异步投递，避免双写不一致"],
       ["幂等（Idempotent）", "同一操作重复执行，结果与执行一次相同；本项目用 processed_event 加业务唯一键实现"],
       ["ngram", "中文没有空格，MySQL 用固定长度（默认 2 字）滑窗切分建全文索引"],
       ["Surefire / Failsafe", "Maven 的两套测试执行器：前者跑单元测试，后者在集成测试阶段跑并可拉起容器"],
       ["覆盖率门禁", "覆盖率低于阈值就让构建失败，而不是只出报告"],
       ["ArchUnit", "用单元测试的形式断言架构规则（分层、依赖方向、命名）的工具"],
       ["软删除", "不真删数据，只写 deleted_at，查询时过滤"]],
      widths=[3.0, 12.2], aligns=["l", "l"])

h1("附录 B　团队 AI 工具使用汇总", page_break=False)
caption("表 B-1　AI 工具使用汇总")
table(["工具", "使用场景", "使用成员", "涉及模块或 PR", "人工验证方式"],
      [["豆包 / AI 编程助手", "文档校对与格式统一、答辩材料结构梳理", "全体", "docs/defense/ 下的 D1–D8 材料", "逐条对照仓库数据核对，数字以 git 与 Actions 记录为准"],
       ["AI 编程助手", "测试用例草案、评审前自查提示", "① ② ④", "单元测试补充，PR #49 / #59 / #62", "生成的用例必须能真实失败：先改坏实现确认测试变红"],
       ["AI 编程助手", "Mermaid 图源与排版脚本", "①", "D2-figures/*.mmd、PR #92", "图与代码逐条比对（如采纳接口路径与返回码），发现并修正一处原图错误"],
       ["AI 辅助检索", "外部文档查阅（Spring Boot、MySQL ngram、Playwright）", "全体", "—", "以官方文档原文为准，不引用二手结论"]],
      widths=[2.8, 4.0, 2.4, 3.8, 5.4], aligns=["l", "l", "c", "l", "l"])

doc.save(OUT)
print("saved", OUT)
