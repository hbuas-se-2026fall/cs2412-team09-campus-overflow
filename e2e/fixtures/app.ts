import { expect, type Page } from '@playwright/test'

let seq = 0

/**
 * 生成一个本次运行专用的账号。
 *
 * 为什么不用 journey.spec.ts 里的种子账号：那两条旅程依赖 demo profile 写入的
 * 2023001 / 2023002，覆盖的是主链路；这里要测的是「注册」本身，以及不依赖种子数据
 * 也能跑通的场景（换一套空库、或 CI 里不启用 demo profile 时同样能跑）。
 *
 * 注意后端对用户名和昵称都做唯一性校验，只加时间戳尾号会撞车
 * （同一毫秒内连开两个账号会报「该昵称已被使用」），所以加了自增序号和随机数。
 */
export function freshUser(prefix = 'e2e') {
  const stamp = Date.now().toString().slice(-7)
  const n = ++seq
  const rand = Math.floor(Math.random() * 900 + 100)
  const username = `${prefix}${stamp}${n}`
  return {
    username,
    password: 'e2epass123',
    displayName: `测试${stamp.slice(-3)}${n}${rand}`,
    email: `${username}@e2e.test`,
  }
}

/** 通过 UI 注册并自动登录（注册表单在 /login 页的「注册」标签下） */
export async function register(page: Page, user: ReturnType<typeof freshUser>) {
  await page.goto('/login')
  await page.getByRole('button', { name: '注册', exact: true }).click()

  await page.getByLabel('学号 / 工号').fill(user.username)
  await page.getByLabel('密码').fill(user.password)
  await page.getByLabel('昵称').fill(user.displayName)
  await page.getByLabel('校园邮箱').fill(user.email)

  await page.getByRole('button', { name: '注册并登录' }).click()
  await expect(page).toHaveURL(/\/$/, { timeout: 20_000 })
  await expect(page.getByRole('button', { name: '退出' })).toBeVisible()
}

/** 用已有账号登录 */
export async function login(page: Page, user: { username: string; password: string }) {
  await page.goto('/login')
  await page.getByRole('button', { name: '登录', exact: true }).first().click()
  await page.getByLabel('学号 / 工号').fill(user.username)
  await page.getByLabel('密码').fill(user.password)
  await page.getByRole('button', { name: '登录', exact: true }).last().click()
  await expect(page).toHaveURL(/\/$/, { timeout: 20_000 })
  await expect(page.getByRole('button', { name: '退出' })).toBeVisible()
}

export async function logout(page: Page) {
  await page.getByRole('button', { name: '退出' }).click()
  await expect(page.getByRole('link', { name: '登录 / 注册' })).toBeVisible()
}

/** 提问。发布成功后应用跳到详情页，返回问题 id 便于后续断言 */
export async function askQuestion(
  page: Page,
  opts: { title: string; body: string; tags: string },
): Promise<number> {
  await page.getByRole('link', { name: '我要提问' }).click()
  await expect(page.getByRole('heading', { name: '提出一个问题' })).toBeVisible()

  await page.getByLabel('标题').fill(opts.title)
  await page.getByLabel('正文').fill(opts.body)
  await page.getByLabel('标签').fill(opts.tags)
  await page.getByRole('button', { name: '发布问题' }).click()

  await expect(page).toHaveURL(/\/questions\/\d+$/)
  await expect(page.getByRole('heading', { name: opts.title, level: 1 })).toBeVisible()

  return Number(page.url().match(/\/questions\/(\d+)$/)![1])
}

/** 打开问题详情页 */
export async function openQuestion(page: Page, title: string) {
  await page.getByRole('link', { name: title, exact: true }).click()
  await expect(page.getByRole('heading', { name: title, level: 1 })).toBeVisible()
}

/** 在详情页提交回答 */
export async function submitAnswer(page: Page, text: string) {
  await page.getByPlaceholder('支持 Markdown，代码请使用 ``` 包裹').fill(text)
  await page.getByRole('button', { name: '提交回答' }).click()
  await expect(page.getByText(text)).toBeVisible()
}