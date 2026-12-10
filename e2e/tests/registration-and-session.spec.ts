import { expect, test } from '@playwright/test'
import { askQuestion, freshUser, login, logout, register } from '../fixtures/app'

/**
 * E2E-06 注册 → 发布问题。
 *
 * journey.spec.ts 用种子账号覆盖「主链路」，这条补的是**注册**本身：
 * 注册是最容易被评委抽查的功能，而种子账号那条路根本走不到注册表单。
 * 顺便验证「发布后真的落库」——刷新页面还在，而不是只在前端状态里。
 */
test('E2E-06 新注册账号可以发布问题，刷新后仍在', async ({ page }) => {
  const user = freshUser('e2e06')
  await register(page, user)

  const title = `E2E 注册流问题 ${Date.now()}`
  await askQuestion(page, {
    title,
    body: '这是端到端测试自动创建的问题，用来验证「注册 → 登录 → 发布」这条链路。',
    tags: '端到端 自动化',
  })

  await page.goto('/')
  const firstTitle = page.locator('.qlist li').first().locator('.qtitle')
  await expect(firstTitle).toHaveText(title)

  // 刷新后仍在，说明真的写库了
  await page.reload()
  await expect(page.getByRole('link', { name: title, exact: true })).toBeVisible()
})

/**
 * E2E-07 退出登录 → 换账号登录。
 *
 * 会话切换是 Cookie + CSRF 最容易出错的地方：退出后如果会话没清干净，
 * 下一个账号会带着上一个的身份操作，这类问题在主链路里看不出来。
 */
test('E2E-07 退出后回到未登录态，可以换另一个账号登录', async ({ page }) => {
  const first = freshUser('e2e07a')
  const second = freshUser('e2e07b')

  await register(page, first)
  await logout(page)

  await register(page, second)
  await expect(page.getByText(second.displayName).first()).toBeVisible()

  await logout(page)
  await login(page, { username: first.username, password: first.password })
  await expect(page.getByText(first.displayName).first()).toBeVisible()
})