# D5 · Git 协作报告

**团队**：Team 09（5 人）　**项目**：CampusOverflow
**数据采集**：2026-12-09　**采集人**：② SM 邓博文
**仓库**：[hbuas-se-2026fall/cs2412-team09-campus-overflow](https://github.com/hbuas-se-2026fall/cs2412-team09-campus-overflow)

---

## 一、分支策略与发布流程

```
main      ← 只接受发布 PR，每个发布版本打 tag
  ↑
develop   ← 日常集成，功能分支合入这里
  ↑
feature/*   fix/*   docs/*   ci/*   chore/*
```

| 规则 | 实际执行 |
|---|---|
| 功能分支从 `develop` 切出 | 迁移后执行；迁移前直接从 `main` 切（早期没有 `develop`） |
| 一个 PR 一件事 | 大部分符合；**#23 违反过一次**（五件事、6290 行），已记入回顾 |
| 合并后删除分支 | 执行；当前仅剩 `main` / `develop` 及少量在审 PR 的分支 |
| 发布走 PR | v1.1.0 / v1.2.0 / v1.2.1 / v1.2.2 四次发布均经 PR（#26、#48、#61、#65） |

**发布记录**

| 标签 | 提交 | 发布 PR | 内容 |
|---|---|---|---|
| v1.0.0 | `55d93c1` | — | 代码完成（107 方法全实现） |
| v1.1.0 | `b772c40` | #26 | 文档交付补全（scrum、ddd、final） |
| v1.2.0 | `211e99d` | #48 | 排行榜、课程成员、简称搜索、移动端 |
| v1.2.1 | `108ad7d` | #61 | Redis 登录降级修复、问答规则 |
| v1.2.2 | `22aa683` | #65 | 公网部署 Redis 健康检查修复 |

## 二、分支保护与 CI 门禁

### Ruleset

| 项 | 配置 |
|---|---|
| 保护分支 | `refs/heads/main`、`refs/heads/develop` |
| 必需审批 | 1 名非作者 |
| 禁止强推 | ✅ |
| 禁止删除分支 | ✅ |
| 允许绕过（bypass） | **无** |

**有效性验证**：配置完成后实测向 `develop` 直接 `git push`，被 GitHub 拒绝：

```
remote: error: GH006: Protected branch update failed for refs/heads/develop.
```

### CI 流水线（5 阶段 + 前端 + 镜像）

| Job | 内容 | 触发 |
|---|---|---|
| 后端构建与验证 | 编译 → 单元测试 → ArchUnit（8 条）→ JaCoCo 覆盖率门禁（≥70%）→ 集成测试（Testcontainers） | push / PR |
| 前端构建 | `npm install` → **ESLint** → `typecheck` → `build` | push / PR |
| 容器镜像构建 | 后端 + 前端镜像 | **仅 main** |

ESLint 是 2026-12-03 补进 CI 的（#60），此前只在本地 pre-commit 钩子里跑。

## 三、仓库迁移与 PR 编号

项目在第 2 周从个人仓库迁入课程组织仓库：

| 阶段 | 仓库 | PR 编号 |
|---|---|---|
| 迁移前（10-22 ~ 10-30） | `H-Canopy/campus-overflow` | #1 – #24（无 #13） |
| 迁移后（10-30 至今） | 当前组织仓库 | #1 – #10，然后 #25 – |

**两个仓库编号各自从 #1 开始，同一数字不是同一件事。** 常见冲突：

| 编号 | 迁移前 | 迁移后 |
|---|---|---|
| #1 | hello 自我介绍 | 运维手册 v1.0 |
| #3 | AnswerCommandService + 投影器 | docs/ddd 迁移 |
| #9 | Answer / Comment / Tags | 同步 main 到 develop |
| #10 | 投影器 15 个测试修复 | 同步 main 到 develop |

**#11 – #24 只存在于迁移前，#25 及以后只存在于当前仓库。** 引用 #1–#10 时必须标注「迁移前」或「迁移后」，规则见 [`docs/README.md`](../README.md)。

**迁移的代价**：迁移前的 24 个 PR、议题与 Actions 历史留在旧仓库，当前仓库的计数只覆盖迁移后。本报告的所有统计**只计当前仓库**，避免重复计数；迁移前的贡献在第四节单列。

## 四、成员协作数据

**统计口径**

| 指标 | 口径 |
|---|---|
| 非合并提交 | `git log --no-merges`，按 `author` 计；同一人不同 `user.name`（`Canopy` / `H-Canopy`）合并计算 |
| 已合并 PR | GitHub API `merged_at != null`，按作者计 |
| 评审 PR 数 | `pulls/{n}/reviews`，**按 PR 去重**（同一 PR 多轮评审只计 1）；含 COMMENT 与 APPROVE |
| 关闭 Issue | Issue `closed_by`，**不等于功能贡献**（例如 ② 关闭的 US-04/05 是自己实现的，④ 关闭的若干 Issue 是代为验收） |

**当前仓库（迁移后）**

| 成员 | 非合并提交 | 已合并 PR | 评审 PR 数 | 关闭 Issue |
|---|---|---|---|---|
| ① huangjiasheng567 | 19 | 11 | 10 | 4 |
| ② H-Canopy | 19 | 14 | 16 | 3 |
| ③ xing-ding | 10 | 9 | 14 | 0 |
| ④ Twh743 | 15 | 12 | 11 | 6 |
| ⑤ 1311948 | 4 | 2 | 6 | 2 |

**迁移前（旧仓库，仅作参考，不计入上表）**

| 成员 | 非合并提交 |
|---|---|
| H-Canopy | 6 |
| huangjiasheng567 | 4 |
| Twh743 | 4 |
| xing-ding | 2 |
| 1311948 | 2 |

**两点如实说明**

1. **⑤ 的提交与 PR 数最低（4 / 2）**。他的产出集中在早期（AnswerCommandService + 两个投影器，旧仓库 #3/#10）和运维手册（当前仓库 #1/#8）。前期贡献没有体现在当前仓库的提交数里，这是迁移带来的统计失真。
2. **提交数受 squash 合并影响**。全程使用 squash，`git log` 上一个 PR 只留一个提交，因此「非合并提交数」远低于实际工作量。**这个指标在本项目里不适合作为贡献度的主要依据**，评审与 PR 数更能反映过程参与。

## 五、实质性评审案例

### 案例 1：PR #34 —— 简称搜索的取舍论证（② 评审）

**改动**：新增 `AbbreviationDictionary`，把「软工」映射到「软件工程」，在 `SearchQuery.terms()` 里做替换。

**评审提出的问题**

| # | 问题 | 作者的处理 |
|---|---|---|
| 1 | `expand()` 里的 `toLowerCase(Locale.ROOT)` 对中文无意义，但将来若加英文简称会有隐患 | 作者在注释里补充了说明，未改代码 |
| 2 | `terms()` 是最上游，将来若有场景不该做简称扩展，需引入开关 | 记录为已知限制 |

**评审给出的正面判断**：类注释里解释了「为什么必须先替换再检索」（ngram 粒度 2，简称既不是 bigram 也不是连续子串），这段推理比代码本身更有价值。

**结果**：批准并合并（#34 → `a0aea29`）。

### 案例 2：PR #41 —— 代码归属错误（② 评审）

**改动**：① 重写自己的个人总结，把 US-03（学生回答）列为自己负责。

**评审发现**

```
Question.accept 在 Question 聚合根里，属于 Q&A 领域层；
AnswerCommandService（提交/编辑/删除/采纳/认证的应用层编排）出自 ⑤ 的 PR #3。
```

**评审意见**：建议改成「US-02 提问、US-04 采纳（领域规则部分）」，或注明应用层编排由 ⑤ 完成。理由：

> 答辩时若被问到「你负责 US-03，说说 AnswerCommandService 怎么写的」，会答不上来。

**结果**：作者在后续版本中修正了归属表述，PR 合并（`883ad50`）。

### 案例 3（补充）：PR #57 —— 统计口径收紧（② 评审）

**发现**：质量报告写「三个 Job 全绿」，但 `images` job 只在 main 执行，PR 页面上只有两个勾。

**处理**：作者改为「backend / frontend 在 push 与 PR 上全绿；images 仅 main 执行」。**这类表述如果不改，答辩时老师扫一眼 PR 页面就能发现对不上。**

## 六、一次合并冲突的完整复盘

**时间**：2026-10-30　**PR**：#10（同步 main → develop）

**现象**：合并 `main` 到 `develop` 时，`docs/ddd/README.md` 报 `add/add` 冲突。

**原因链**

```
第 1 步  #3（docs/domain → docs/ddd 迁移）在 main 上新增了 docs/ddd/README.md
第 2 步  #6（流程模板）的分支从 #3 之后切出，本身已含该文件
第 3 步  #6 合并进 develop 时，develop 的基线还没有 docs/ddd/
          → git 认为这个文件在 develop 侧也是「新增」
第 4 步  两边都新增同一路径 = add/add 冲突
```

**处理**：取 `main` 版本（两份内容一致，无信息丢失），提交 `c1bc620`，PR #10 合并。

**根因不在 git，在流程**：同一个改动经两条路径（main 与 develop）各自进入，是分支模型不统一造成的。迁移前后混用「直接进 main」和「进 develop」两种模式，才让同一文件被算作两次新增。

**改进**：迁移完成后统一为 `develop` 集成、`main` 只收发布 PR；此后 cross-branch 同步一律走 PR（#9、#10、#39、#64、#72）。

## 七、协作中的不足

1. **「批了」与「合了」长期脱节**。发生过三次明显空转：#3/#4 获批 21 小时无人合并；#10 获批后挂 3 天；#65 获批 6 小时无人合。章程后来补了「批完即合」，但仍靠人盯。
2. **分支模型中途才统一**。前四周所有人都往 `main` 提，`develop` 是 10-30 才建的，导致 PR 历史里两种模式并存。
3. **一个 PR 塞多件事**。#23 一个 PR 改了五件事、6290 行，评审只能看个大概；#29 把 prettier 格式化混进功能改动；#63 一度夹带两个无关前端文件。
4. **统计口径反复**。评审次数在 36 / 41 / 49 / 53 / 54 / 55 之间变化，原因是没写清「去重与否」「截至哪天」。现在统一写成「截至某日，按 PR 去重 N 次」。
5. **早中期没有 Issue**。14 个用户故事的 Issue 是 11-05 才建的，此前的需求跟踪只靠 Backlog 文档，看板与代码长期对不上。

## 八、证据链接与截图要求

**已可核对**

| 证据 | 位置 |
|---|---|
| 分支保护规则 | 仓库 Settings → Rules（`main`、`develop`） |
| CI 流水线定义 | [`.github/workflows/ci.yml`](../../.github/workflows/ci.yml) |
| CI 运行历史 | [Actions](https://github.com/hbuas-se-2026fall/cs2412-team09-campus-overflow/actions) |
| PR 与评审 | [Pull requests](https://github.com/hbuas-se-2026fall/cs2412-team09-campus-overflow/pulls?q=is%3Apr) |
| Issue 与里程碑 | [Issues](https://github.com/hbuas-se-2026fall/cs2412-team09-campus-overflow/issues?q=is%3Aissue) |
| 看板 | [CampusOverflow 开发看板](https://github.com/orgs/hbuas-se-2026fall/projects/26) |
| 迁移前仓库 | [H-Canopy/campus-overflow](https://github.com/H-Canopy/campus-overflow) |

**需要本人补的截图**（② 提供）

| # | 页面 | 截图要求 |
|---|---|---|
| 1 | Settings → Rules → `protect-main-develop` | 完整规则集页面，能看清 5 条规则与 bypass 为空 |
| 2 | 直接 push 被拒的终端输出 | 显示 `remote: error: GH006` 那几行 |
| 3 | Actions 一次完整运行的 job 列表 | 三个 job + 各自耗时，**优先用 v1.2.2 之后的 run** |
| 4 | 看板 Board 视图 | 五列 + 14 张卡片，状态与 Issue 一致 |
| 5 | PR 列表（按 merged 筛选） | 能看到 PR 总数与合并状态 |

## 九、结论

```
分支策略   两分支 + 保护规则，发布走 PR，4 次发布有据可查
评审       5 人全部参与，无自批；有 3 个可追溯的实质案例
CI         5 阶段后端门禁 + 前端 lint/typecheck/build，镜像仅 main
主要问题   批了不合的惯性、早期无 Issue、个别 PR 过大
```

**一句话**：流程是跑通的，证据链完整；短板在「执行节奏」而非「制度缺失」。