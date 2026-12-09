import { expect, test, type Page } from '@playwright/test'

const PASSWORD = 'Campus2026'
const STUDENT_A = { username: '2023001', name: '小明' }
const STUDENT_B = { username: '2023002', name: '小红' }

/**
 * 登录并断言成功（头部显示昵称）。
 *
 * 账号来自 `DemoDataSeeder`，它对 `@Profile("demo")` 生效——
 * 后端必须用 `--spring.profiles.active=dev,demo` 启动（只写 dev 不会写入种子账号）。
 * 登录失败时给出可执行的提示，而不是让断言干等 15 秒。
 */
async function login(page: Page, user: { username: string; name: string }) {
  await page.goto('/login')
  await page.getByPlaceholder('输入学号或工号').fill(user.username)
  await page.getByPlaceholder('输入密码').fill(PASSWORD)
  await page.locator('button.primary').click()

  try {
    await expect(page).not.toHaveURL(/\/login/, { timeout: 15_000 })
  } catch {
    const err = await page
      .locator('p.error')
      .innerText()
      .catch(() => '')
    throw new Error(
      `账号 ${user.username} 登录失败${err ? `：${err.trim()}` : '（页面未给出错误信息）'}。\n` +
        `E2E 依赖 demo profile 写入的种子账号，请确认后端以 ` +
        `--spring.profiles.active=dev,demo 启动（DemoDataSeeder 仅在 demo profile 生效）。`,
    )
  }

  await expect(page.getByText(user.name).first()).toBeVisible({ timeout: 20_000 })
}

/**
 * 端到端旅程：登录 → 中文搜索 → 提问 → 回答 → 投票 → 采纳。
 *
 * 覆盖的验收点：
 *  - 会话认证（HttpOnly Cookie + CSRF）
 *  - US-01 按课程/标签提问
 *  - 中文全文检索（ngram）
 *  - US-03 回答
 *  - US-05 投票
 *  - US-04 采纳（触发声誉与通知）
 */
test('完整旅程：学生提问 → 另一学生回答 → 提问者采纳', async ({ browser }) => {
  const marker = `E2E-${Date.now()}`
  const title = `E2E 冒烟：红黑树插入后为什么要旋转（${marker}）`

  // ---------- 1. 学生 A 登录 ----------
  const ctxA = await browser.newContext()
  const studentA = await ctxA.newPage()
  await login(studentA, STUDENT_A)

  // ---------- 2. 中文搜索确实在过滤（证伪式断言） ----------
  // 只断言「列表里有条目」是空断言：首页默认就有列表，搜索完全失效也能通过。
  // 改为检查「不该出现的条目必须消失」——搜索一旦不生效，旧列表还在，断言立刻红。
  await expect(studentA.locator('.qlist li').first()).toBeVisible() // 先等首屏列表渲染完
  const beforeCount = await studentA.locator('.qlist li').count()
  expect(beforeCount).toBeGreaterThan(1) // 少于两条数据就没法证明"筛选"了任何东西

  await studentA.getByPlaceholder('搜索问题（支持中文全文检索）').fill('红黑树')

  await expect(
    studentA.locator('.qlist li').filter({ hasNotText: '红黑树' }),
  ).toHaveCount(0)

  const afterCount = await studentA.locator('.qlist li').count()
  expect(afterCount).toBeGreaterThan(0) // 不能把结果搜成空
  expect(afterCount).toBeLessThan(beforeCount) // 必须真的筛掉了东西

  // ---------- 3. 学生 A 提问（带标签与课程） ----------
  await studentA.getByRole('link', { name: '我要提问' }).click()
  await studentA.getByLabel(/标题/).fill(title)
  await studentA.getByLabel(/正文/).fill(
    '插入新节点后父节点为红、叔节点为黑，此时仅改变颜色无法恢复黑高平衡。' +
      '想确认这类情形是否必须通过旋转处理，以及左旋/右旋的选择依据。\n\n' +
      '```java\nvoid insertFixup(Node z) { /* ... */ }\n```',
  )
  await studentA.getByLabel(/标签/).fill('数据结构 红黑树')
  await studentA.getByLabel(/所属课程/).selectOption({ index: 1 })
  await studentA.getByRole('button', { name: '发布问题' }).click()

  await expect(studentA).toHaveURL(/\/questions\/\d+/, { timeout: 20_000 })
  const questionUrl = studentA.url()
  await expect(studentA.getByRole('heading', { name: title })).toBeVisible()

  // 自己的问题不应出现「写回答」入口（US-03 自答限制）
  await expect(studentA.getByRole('heading', { name: '写回答' })).toHaveCount(0)

  // ---------- 4. 学生 B 登录并回答 ----------
  const ctxB = await browser.newContext()
  const studentB = await ctxB.newPage()
  await login(studentB, STUDENT_B)

  await studentB.goto(questionUrl)
  await expect(studentB.getByRole('heading', { name: title })).toBeVisible()

  const answerText = `叔节点为黑时确实必须旋转：此时父红叔黑，变色无法保持黑高一致，${marker}`
  await studentB.locator('.answer-form textarea').fill(answerText)
  await studentB.getByRole('button', { name: '提交回答' }).click()

  const answerPost = studentB.locator('.post', { hasText: marker })
  await expect(answerPost).toBeVisible({ timeout: 20_000 })
  await expect(answerPost.getByText(STUDENT_B.name)).toBeVisible()

  // ---------- 5. 学生 A 刷新后投票 ----------
  await studentA.reload()
  const answerForA = studentA.locator('.post', { hasText: marker })
  await expect(answerForA).toBeVisible()

  const scoreBefore = await answerForA.locator('.votebox b').innerText()
  await answerForA.locator('.votebox button').first().click()
  await expect(answerForA.locator('.votebox b')).not.toHaveText(scoreBefore, {
    timeout: 20_000,
  })

  // ---------- 6. 学生 A 采纳 ----------
  await answerForA.getByRole('button', { name: '采纳此回答' }).click()
  await expect(answerForA.locator('.check-mark')).toBeVisible({ timeout: 20_000 })
  await expect(answerForA.getByRole('button', { name: '采纳此回答' })).toHaveCount(0)

  await ctxA.close()
  await ctxB.close()
})

/**
 * US-10 回归：我的声誉卡片。
 * 排行榜页曾因 api.reputation() 从未被调用而缺少这块内容。
 */
test('排行榜页展示「我的声誉」卡片', async ({ page }) => {
  await login(page, STUDENT_A)

  await page.getByRole('link', { name: '排行榜' }).click()
  await expect(page.locator('.my-rep')).toBeVisible({ timeout: 20_000 })
  await expect(page.locator('.my-rep')).toContainText('声誉')
})
