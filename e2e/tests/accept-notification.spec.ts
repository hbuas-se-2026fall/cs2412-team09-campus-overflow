import { expect, test } from '@playwright/test'
import { askQuestion, freshUser, openQuestion, register, submitAnswer } from '../fixtures/app'

/**
 * E2E-08 采纳答案 → 回答者收到通知。
 *
 * 这条补的是异步链路：采纳会发领域事件，经发件箱 → 投影器 → 通知表，通知页再读出来。
 * 同步链路（票数变化、采纳标记）journey.spec.ts 已经覆盖了，但如果没人验证投影结果，
 * 通知投影挂了都不会有人发现——我们确实踩过：徽章通知的 link 为 null 时通知页整页白屏。
 */
test('E2E-08 采纳答案后，回答者收到「你的回答被采纳了」通知', async ({ browser }) => {
  const asker = freshUser('e2e08a')
  const answerer = freshUser('e2e08b')

  // 提问者
  const ctxA = await browser.newContext()
  const pageA = await ctxA.newPage()
  await register(pageA, asker)

  const title = `E2E 采纳通知 ${Date.now()}`
  await askQuestion(pageA, {
    title,
    body: '端到端测试：B 回答，A 采纳，随后检查 B 的通知中心。',
    tags: '端到端',
  })

  // 回答者
  const ctxB = await browser.newContext()
  const pageB = await ctxB.newPage()
  await register(pageB, answerer)
  await pageB.goto('/')
  await openQuestion(pageB, title)
  await submitAnswer(pageB, '这是学生 B 的回答，稍后会被采纳。')

  // A 采纳
  await pageA.goto('/')
  await openQuestion(pageA, title)
  await pageA.getByRole('button', { name: '采纳此回答' }).first().click()
  await expect(pageA.locator('.check-mark')).toBeVisible()

  // B 的通知：先轮询接口等投影落库（发件箱默认 500ms 一轮），再断言页面能渲染出来
  await expect
    .poll(
      async () => {
        const res = await pageB.request.get('/api/v1/notifications')
        if (!res.ok()) return 0
        const body = (await res.json()) as { items: { title: string }[] }
        return body.items.filter((n) => n.title.includes('你的回答被采纳了')).length
      },
      { timeout: 30_000, intervals: [500, 1000, 2000] },
    )
    .toBeGreaterThan(0)

  // 再确认通知中心页面能把它渲染出来（新开标签页，避免旧页面的挂起请求干扰）
  const notifPage = await ctxB.newPage()
  await expect
    .poll(
      async () => {
        await notifPage.goto('/notifications', { waitUntil: 'domcontentloaded' })
        await notifPage
          .locator('.plain li')
          .first()
          .waitFor({ timeout: 2_000 })
          .catch(() => undefined)
        return notifPage.getByText('你的回答被采纳了').count()
      },
      { timeout: 30_000, intervals: [1_500] },
    )
    .toBeGreaterThan(0)

  await notifPage.close()
  await ctxA.close()
  await ctxB.close()
})