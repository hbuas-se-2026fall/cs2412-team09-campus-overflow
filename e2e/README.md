# 端到端测试（E2E）

浏览器中的完整用户旅程，对应课程《测试报告》（D4）的**第三层**：单元测试 → 集成测试 → **端到端测试**。

## 前置条件

| 依赖 | 说明 |
|---|---|
| MySQL | 已启动（3306） |
| 后端 | 8080 运行中，**且必须带 `demo` profile**：`--spring.profiles.active=dev,demo` |
| 浏览器 | Playwright 首次运行需 `npx playwright install chromium` |

> ⚠️ **只写 `dev` 是不够的。** `DemoDataSeeder` 上标的是 `@Profile("demo")`——
> 不带 `demo` 就不会写入 `2023001` / `2023002` 这两个账号，两条用例都会卡在登录。
> 登录失败时测试会直接报「请确认后端以 dev,demo 启动」，不会让你对着超时猜。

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
| `完整旅程：学生提问 → 另一学生回答 → 提问者采纳` | 会话认证、US-01 提问、**中文 ngram 检索**、US-03 回答、US-05 投票、US-04 采纳 |
| `排行榜页展示「我的声誉」卡片` | US-10 回归（该卡片曾因前端未调用 `api.reputation()` 而缺失） |

### 搜索那一步为什么用「证伪式」断言

```ts
const beforeCount = await studentA.locator('.qlist li').count()
await studentA.getByPlaceholder('搜索问题（支持中文全文检索）').fill('红黑树')

// 搜索生效后，列表里不允许存在不含关键词的条目
await expect(studentA.locator('.qlist li').filter({ hasNotText: '红黑树' })).toHaveCount(0)
expect(await studentA.locator('.qlist li').count()).toBeLessThan(beforeCount)
```

只断言「列表里有条目」是**空断言**——首页默认就加载列表，搜索完全失灵也能通过。
这里检查的是「不该出现的条目必须消失」：搜索一旦不生效，旧列表还在，断言立刻红。

## 测试账号

| 账号 | 密码 | 角色 |
|---|---|---|
| `2023001` 小明 | `Campus2026` | 学生 A（提问者） |
| `2023002` 小红 | `Campus2026` | 学生 B（回答者） |

> ⚠️ **这是演示口令，不是生产口令。**
> 仓库是 public，`deploy/docker-compose.yml` 又能一键起整套服务。
> **若把演示站挂到公网，任何人都能用这组口令登录。**
> 上线前必须换掉种子数据里的口令（或干脆不公开地址），别把演示环境当成正式环境用。

## 注意

- **依赖库里已有问题数据**：搜索用例要求「至少一条含关键词、至少一条不含」，
  空库会让它失败——这不是缺陷，是没数据可测。用 `dev,demo` 启动即可获得种子数据。
- **会写入真实数据**：每次运行创建一条标题带 `E2E-<时间戳>` 的问题，反复运行会累积。演示前如需干净数据，用空库重新 seed。
- **不重试**（`retries: 0`）：旅程每跑一次就插一条数据，重试会让一次 `npm test` 出现两条；
  更重要的是，演示时「第一次红、重试才绿」说明系统不稳，只是被重试掩盖了。
- 串行执行（`workers: 1`），因为旅程之间有数据依赖。
- 失败时会保留 trace / 截图 / 视频到 `test-results/`，可直接用于排查。

## 补充用例：不依赖种子数据的三条旅程

上面 `tests/journey.spec.ts` 走的是种子账号的主链路。另有两条文件补的是主链路覆盖不到的地方，
它们**不用种子账号**，每次都现注册一个账号（`fixtures/app.ts` 的 `freshUser()`）：

| 编号 | 文件 | 覆盖点 | 为什么需要 |
|---|---|---|---|
| E2E-06 | `tests/registration-and-session.spec.ts` | 注册 → 发布 → 列表首位 → 刷新仍在 | 注册是最容易被抽查的功能，而种子账号那条路走不到注册表单；刷新后仍在验证真的落库 |
| E2E-07 | `tests/registration-and-session.spec.ts` | 退出 → 换账号登录 | 会话没清干净会带着上一个身份操作，主链路里看不出来 |
| E2E-08 | `tests/accept-notification.spec.ts` | 采纳 → 回答者收到通知 | 采纳后的通知是异步投影，同步链路全绿也不代表投影没挂 |

```bash
npx playwright test tests/registration-and-session.spec.ts tests/accept-notification.spec.ts
```

**和主链路的关键差别**：这三条在任何库上都能跑，不需要 `dev,demo`。实测踩过：
长期使用的开发库里 `2023001` 已被删除、而昵称「小明」被别的账号占用（重建会报 `ID-2002`），
此时 `journey.spec.ts` 会挂在登录，而这三条照常通过。

## 在 CI 里跑（手动触发）

E2E 需要完整栈，**不挂在 push / PR 上**，只在发布前手动跑：

```bash
gh workflow run e2e.yml            # 或在 Actions 页面点 Run workflow
```

工作流 `.github/workflows/e2e.yml` 会：compose 起栈 → 等 `/api/v1/questions` 就绪 →
装 Playwright → 跑测试 → 上传报告 → `down -v` 清理。

> 这条流水线的价值不在「每次都跑」，而在于**它存在**：
> 长期不跑，Playwright 与浏览器版本会悄悄腐化，等到发布前才发现跑不起来。
> 因此发布检查清单里要求手动跑一次并记录结果。

## 现场演示用法

答辩演示第 7 步要求「运行一次测试」。推荐命令：

```bash
cd e2e && npm run test:headed -- --grep 旅程
```

加 `--headed` 后浏览器可见，评委能直接看到登录、提问、回答、采纳的真实操作。
