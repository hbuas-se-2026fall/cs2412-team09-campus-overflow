# 端到端测试（E2E）

浏览器中的完整用户旅程，对应课程《测试报告》（D4）的**第三层**：单元测试 → 集成测试 → **端到端测试**。

## 前置条件

| 依赖 | 说明 |
|---|---|
| MySQL | 已启动（3306） |
| 后端 | 8080 端口运行中，且已载入演示数据（`dev` profile 的 `DemoDataSeeder`） |
| 浏览器 | Playwright 首次运行需 `npx playwright install chromium` |

前端 dev server 会由 `playwright.config.ts` 的 `webServer` 自动拉起；已在运行则复用。

## 运行

```bash
cd e2e
npm install
npx playwright install chromium   # 只需一次
npm test
```

常用参数：

```bash
npm run test:headed     # 显示浏览器，便于现场演示
npm test -- --grep 旅程  # 只跑旅程这一个用例
npm run report          # 打开 HTML 报告
```

## 覆盖范围

| 用例 | 覆盖 |
|---|---|
| `完整旅程：学生提问 → 另一学生回答 → 提问者采纳` | 会话认证、US-01 提问、中文搜索、US-03 回答、US-05 投票、US-04 采纳 |
| `排行榜页展示「我的声誉」卡片` | US-10 回归（该卡片曾因前端未调用 `api.reputation()` 而缺失） |

旅程内的两个账号：

| 账号 | 密码 | 角色 |
|---|---|---|
| `2023001` 小明 | `Campus2026` | 学生 A（提问者） |
| `2023002` 小红 | `Campus2026` | 学生 B（回答者） |

## 注意

- **会写入真实数据**：每次运行创建一条标题带 `E2E-<时间戳>` 的问题，反复运行会累积。演示前如需干净数据，用空库重新 seed。
- 串行执行（`workers: 1`），因为旅程之间有数据依赖。
- 失败时会保留 trace / 截图 / 视频到 `test-results/`，可直接用于排查。

## 现场演示用法

答辩演示第 7 步要求「运行一次测试」。推荐命令：

```bash
cd e2e && npm run test:headed -- --grep 旅程
```

加 `--headed` 后浏览器可见，评委能直接看到登录、提问、回答、采纳的真实操作。
