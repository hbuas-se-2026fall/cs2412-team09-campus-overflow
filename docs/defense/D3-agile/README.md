# D3 · 敏捷过程证据包

> 本目录是**提交用证据包**：`product-backlog.md`、`sprint-1.md` ~ `sprint-4.md`、`burndown/` 燃尽图按模板要求归档在此。
> 原件的唯一来源仍是 `docs/scrum/` 与 `docs/backlog/`，此处为按模板整理后的副本（2026-12-10 归档），改动请回原目录再同步，避免两份分叉。
> 采集日期：2026-12-09　｜　归档整理：2026-12-10

## 一、Product Backlog 与 Issue 对应

| 位置 | 内容 |
|---|---|
| [`product-backlog.md`](product-backlog.md)（副本：[`docs/backlog/product-backlog.md`](../../backlog/product-backlog.md)） | 14 条用户故事（US-01 ~ US-14），含优先级、故事点、Sprint 归属、交付状态 |
| [`docs/backlog/story-map.md`](../../backlog/story-map.md) | 故事地图：按用户旅程组织的故事线 |
| [`docs/backlog/stories/`](../../backlog/stories/) | 8 条 Gherkin 验收标准（US-02 ~ US-09） |
| Issue #11 – #24 | 14 条用户故事对应的 Issue，带 `type:story`、`ctx:*` 标签与 Sprint 里程碑 |

**对应关系**：US-xx 编号与 Issue 编号一一对应（US-01 → #11，US-14 → #13，US-12 → #24）。

## 二、Sprint 计划、执行、评审、回顾

| Sprint | 文件（本包副本 → 原件） | 计划点数 | 完成点数 | 完成率 |
|---|---|---|---|---|
| Sprint 0 | [`sprint-0.md`](../../scrum/sprint-0.md)（仅原件，模板未要求） | 12 | 12 | 100% |
| Sprint 1 | [`sprint-1.md`](sprint-1.md) → [原件](../../scrum/sprint-1.md) | 52 | 52 | 100% |
| Sprint 2 | [`sprint-2.md`](sprint-2.md) → [原件](../../scrum/sprint-2.md) | 26 | 26 | 100% |
| Sprint 3 | [`sprint-3.md`](sprint-3.md) → [原件](../../scrum/sprint-3.md) | 27 | 27 | 100% |
| Sprint 4 | [`sprint-4.md`](sprint-4.md) → [原件](../../scrum/sprint-4.md) | 18 | 11 | 61.1% |
| **合计（S1–S4）** | — | **123** | **116** | **94.3%** |

每份含五节：计划 / 执行结果 / 评审 / 回顾 / 燃尽图。

### 燃尽图（模板要求 `burndown/`）

五张图由各 Sprint 第五节表里的数据直接生成（实际剩余点数 + 理想线），不是另画一套：

| Sprint | 图 |
|---|---|
| Sprint 0 | [`burndown/burndown-sprint-0.png`](burndown/burndown-sprint-0.png) |
| Sprint 1 | [`burndown/burndown-sprint-1.png`](burndown/burndown-sprint-1.png) |
| Sprint 2 | [`burndown/burndown-sprint-2.png`](burndown/burndown-sprint-2.png) |
| Sprint 3 | [`burndown/burndown-sprint-3.png`](burndown/burndown-sprint-3.png) |
| Sprint 4 | [`burndown/burndown-sprint-4.png`](burndown/burndown-sprint-4.png) |

Sprint 4 的曲线停在 7 点，与结果表一致：W15 末仍有视频（5 点）与交付核对（2 点）未完成。


## 三、站会记录

| 位置 | 内容 | 状态 |
|---|---|---|
| [`docs/scrum/standups.md`](../../scrum/standups.md) | 各 Sprint 站会条目，共 220 行 | 🟡 **缺具体日期与出勤**，已在文末「已知缺失」标注 |

**2026-12-09 修订**：Sprint 4 中与 US-12 管理员封禁相关的 6 条记录（涉及 ①②③ 三人）与实际交付不符，已逐条加注说明并保留原文，见该文件「已知缺失与本次修订记录」一节。

## 四、看板证据

| 项 | 位置 |
|---|---|
| 在线看板 | https://github.com/orgs/hbuas-se-2026fall/projects/26（View 1） |
| 列 | Backlog → Sprint Backlog → In Progress → In Review → Done |
| 卡片 | 14 张，对应 US-01 ~ US-14 |
| 字段 | Status（五档）、Linked pull requests、Sub-issues progress |

### 截图

| 图 | 链接 | 说明 |
|---|---|---|
| Board 五列 | [`screenshots/board-kanban-20261213.png`](screenshots/board-kanban-20261213.png) | 抓取于 2026-12-13 17:50；分布：Backlog 2（US-14、US-12）、Sprint Backlog 0、In Progress 0、In Review 0、Done 12 |
| Table 视图 | [`screenshots/board-table-20261213.png`](screenshots/board-table-20261213.png) | 同一时点；14 行全量，含 Status 与关联 PR（#50、#49） |

两张图都是浏览器实际画面的屏幕截图（含地址栏与面包屑，可对时点），未经拼接或重绘。

**看板保存的布局是 Table**；Board 五列那张是按同一视图加了布局参数渲染的：`https://github.com/orgs/hbuas-se-2026fall/projects/26/views/1?layout=board`。打开该链接即可看到与截图一致的 Board 画面——没有改 View 1 已保存的配置（页面上的布局切换属草稿，截完已 Discard）。

看板现状与 README 其余部分一致：Backlog 里剩下 US-14（移动端适配）和 US-12（管理员封禁，Closed as not planned），其余 12 张卡片在 Done。

## 五、回顾改进措施及落实情况

| Sprint | 改进项 | 落实情况 |
|---|---|---|
| S0 | 每天开工同步改哪些文件 | 部分落实，中期仍有两人改同一块 |
| S1 | PR 标题带模块名 | ✅ 落实 |
| S2 | 截图统一在合并后的 main 生成 | ✅ 落实（此后未再返工） |
| S3 | 评审第一天就分配到人 | ✅ 落实（此后每个 PR 当天有评审） |
| S3 | CI 红了当场修 | ✅ 落实 |
| S4 | 交付前逐项核对 V3 第 9.4 节 | ✅ 落实（本文档即产物） |

**未落实的**：「批完即合」写了规则但三次出现空转（#3/#4、#10、#65），属执行问题。

## 六、与模板要求的差异（如实说明）

| 模板要求 | 本项目实际 |
|---|---|
| 3–4 个为期两周的 Sprint | 5 个 Sprint，长度按指导书阶段划分（W1–W2 / W3–W6 / W7–W10 / W11–W13 / W14–W15），**Sprint 1 为 4 周** |
| 站会有日期与出勤 | 记录为 Day 1–Day 5，**无具体日期、无出勤列**，无法还原，不补造 |
| 每个 Sprint 有燃尽图 | ✅ 五份均有，已导出为 `burndown/*.png` |
| 回顾有改进项与负责人 | ✅ 有，见各 Sprint 第四节 |

## 七、已知缺失清单

| # | 缺失 | 影响 | 处理 |
|---|---|---|---|
| 1 | 站会缺具体日期 | 无法证明「每天开会」 | 如实标注，不补造 |
| 2 | 出勤未记录 | 无法统计参与率 | 同上 |
| 3 | Sprint 4 剩 7 点（视频与交付核对） | 完成率 61.1% | 待答辩材料完成后更新 |
| 4 | 早期无 Issue（11-05 才建） | 11-05 前的看板与代码无法对应 | 说明为流程演进，不追溯 |