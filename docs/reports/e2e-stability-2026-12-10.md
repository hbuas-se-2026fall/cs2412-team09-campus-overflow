# E2E 稳定性证据：连续 10 轮

> 采集时间：2026-12-10 10:47–10:52　｜　执行人：③ 涂齐辉
> 环境：JDK 21.0.13 · Spring Boot（`dev,demo`）· MySQL 8.0 · Chromium 1255 · Playwright

## 为什么要做这件事

单次跑绿不能说明测试稳定——**偶发失败的用例，跑一次大概率也是绿的**。
答辩要求「端到端测试连续 10 次通过」，验的是同一件事：**这套用例是不是可靠**。

## 方法

```bash
cd e2e
for i in $(seq 1 10); do
  npx playwright test --reporter=line
done
```

每轮完整执行全部 5 条用例，不做筛选、不重试（`retries: 0`）。

## 结果

| 轮次 | 退出码 | 墙钟耗时 | 用例结果 |
|---:|---:|---:|---|
| 1 | 0 | 21s | 5 passed (18.5s) |
| 2 | 0 | 22s | 5 passed (19.9s) |
| 3 | 0 | 19s | 5 passed (17.3s) |
| 4 | 0 | 20s | 5 passed (17.7s) |
| 5 | 0 | 23s | 5 passed (20.3s) |
| 6 | 0 | 20s | 5 passed (17.5s) |
| 7 | 0 | 20s | 5 passed (17.6s) |
| 8 | 0 | 19s | 5 passed (16.7s) |
| 9 | 0 | 20s | 5 passed (17.3s) |
| 10 | 0 | 20s | 5 passed (16.6s) |

**汇总：10 轮 × 5 条 = 50 次执行，0 失败，0 重试。**
单轮用例耗时 16.6–20.3 秒（均值 17.9 秒），墙钟 19–23 秒。

## 结论

- **10/10 轮全绿**，无一轮需要重试
- 耗时波动 ≤ 3.7 秒，没有出现"越跑越慢"（数据累积导致列表变长的影响可忽略）
- 未观察到 flaky（同一用例在不同轮次表现一致）

## 副作用与清理

旅程与注册流用例会**写真实数据**：每轮新增 2 条问题（`E2E 冒烟：…` / `E2E-06 …`），
10 轮共 **20 条**。本地库问题总数从 12 涨到 45（含此前手工运行累积）。

**演示前必须 `docker compose down -v` 重建**，否则列表里会混着 E2E 数据，
与 D6 要求的「20 个问题、2 门课」不符。这一点已写在 D6 的第一步。

## 复现方式

```bash
# 后端（另开一个终端）
cd backend && java -jar co-bootstrap/target/campus-overflow.jar \
  --spring.profiles.active=dev,demo

# 连续 10 轮
cd e2e && for i in $(seq 1 10); do npx playwright test --reporter=line; done
```

> 前端 dev server 由 `playwright.config.ts` 的 `webServer` 自动拉起，不需要手动启动。
