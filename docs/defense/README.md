# 答辩材料归档（docs/defense）

本目录存放课程答辩要求的正式材料（D1–D6、D8），供评委与教学平台核对。目录本身随仓库版本化，材料状态以本文件为准。

**归档日期**：2026-12-09　**对应代码版本**：v1.2.2（main `22aa683`）

## 一、材料清单与状态

| 编号 | 材料 | 仓库内位置 | 状态 | 待办 |
| --- | --- | --- | --- | --- |
| D1 | 答辩演示文稿 | `docs/defense/D1-答辩演示文稿.pptx` / `.pdf` | ⏳ 待落盘 | 由现有飞书 10 页扩至 12–16 页后导出 PPTX 与 PDF |
| D2 | 项目总结报告 | `docs/defense/D2-项目总结报告.md` | ✅ 已完成 | 如需 Word/PDF 版，按模板另存 |
| D3 | 敏捷过程证据包 | `docs/scrum/`、`docs/backlog/` | ⚠️ 部分 | 补站会真实日期、出勤、看板与 Actions 截图；演示数据依赖空库重建（`down -v`） |
| D4 | 测试报告 | `docs/defense/D2-项目总结报告.md` 第 6 章 + `docs/reports/` | ⚠️ 部分 | 归档 JaCoCo HTML、E2E 实跑截图、缺陷统计表 |
| D5 | Git 协作报告 | `docs/defense/D2-项目总结报告.md` 第 2 章 | ⚠️ 部分 | 补 Ruleset、看板、PR 评审、Actions 截图 |
| D6 | 演示脚本与录屏 | `docs/defense/D6-演示脚本.md` | ⚠️ 部分 | 录制备用视频（≤5 分钟）并提交教学平台 |
| D7 | 源码与部署说明 | `README.md`、`docs/ops/runbook.md` | ⚠️ 部分 | 创建 `v1.0-final` 标签；公网部署未验证；演示环境需空库重建（`down -v`） |
| D8 | 个人贡献声明 | `docs/final/personal-summary-*.md`（5 份） | ⚠️ 部分 | 3 份缺本人签名段，按模板补证据与 AI 声明 |
| D9 | 同伴互评 | — | ⏳ 答辩后 | 每人独立填写，答辩后 24 小时内提交 |

## 二、答辩前必须执行的命令

```bash
# 1) 清空旧数据卷后起本地栈（需 Docker）
#    DemoDataSeeder 有幂等守卫：库里有 admin01 就跳过，不清卷看不到新增的问题
docker compose -f deploy/docker-compose.yml down -v
docker compose -f deploy/docker-compose.yml up -d --build

# 2) 后端单独启动并带上演示数据（dev + demo 两个 profile 缺一不可）
mvn spring-boot:run -pl co-bootstrap -Dspring-boot.run.profiles=dev,demo

# 3) 浏览器端到端（已在 develop 的 e2e/ 目录，依赖 dev+demo 起的后端）
cd e2e && npm install && npx playwright install chromium && npm test

# 4) 现场展示后端测试（JDK 21）
cd backend && mvn -B clean test -DskipITs jacoco:report
```

演示账号（密码均为 `Campus2026`）：管理员 `admin01`、教师 `T2001`、助教 `TA3001`、学生 `2023001` 小明 / `2023002` 小红 / `2023003` 小刚。

## 三、提交前自查

- [ ] 代码版本与标签一致：`git rev-parse v1.0-final` 与 main head 相同
- [ ] 文档数据一致：README、D2 报告、质量报告引用同一个测试数（130）与覆盖率（77.9%，带日期）
- [ ] D1–D6、D8 均在本目录可见，且已同步提交教学平台
- [ ] 演示环境可从空库启动（清库后按第二节命令跑一次）
- [ ] 实际测试结果留档（终端输出截图 + JaCoCo HTML）
- [ ] 备用录屏本地可播放（离线文件，不依赖网络）

## 四、口径约定（避免答辩时被抓）

1. **测试数**：Surefire 130 个 / 24 个测试类 / 0 失败 0 跳过；Failsafe 3 个（需 Docker）。引用必须带「JDK 21、2026-12-03、main `108ad7d`」。
2. **覆盖率**：领域层 77.9%（480/616 行），不是全项目覆盖率；全项目 SonarQube 口径为 32.8%，两者不可互换。
3. **评审次数**：写成「截至 2026-12-09 09:35，共 55 次」（按 PR 维度去重）。这是个会变的数：同日 09:05 为 54（#66 批准前）、12-08 为 53、12-03 为 49。不要把任何时点写成“当前值”，也不要拿更新的数去否定更早的数——都只是“截至某日”。
4. **公网部署**：`docker-compose.public.yml` 只做过静态自检，**未在真实服务器验证**，不得表述为“已上线”。
5. **E2E**：已合入 develop（PR #66）；CI 里是 `workflow_dispatch` 手动触发，不随 push/PR 运行，Actions 上尚未实跑留档。答辩引用时以本地实测为准（2 passed，12.1s）。
