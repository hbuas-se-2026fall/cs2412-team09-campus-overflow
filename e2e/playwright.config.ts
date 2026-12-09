import { defineConfig, devices } from '@playwright/test'

/**
 * CampusOverflow 端到端测试配置。
 *
 * 前置条件（测试脚本不负责启动后端）：
 *   1. MySQL 已启动
 *   2. 后端在 8080 运行，且**必须带 demo profile**：
 *      `--spring.profiles.active=dev,demo`
 *      只写 dev 不会执行 DemoDataSeeder，2023001 / 2023002 这两个账号不存在，登录必失败。
 *   3. 数据库里有演示数据（同一 seeder 写入的问题与标签）
 *
 * 前端 dev server 会由下方 webServer 自动拉起；如果已经在跑则复用。
 */
export default defineConfig({
  testDir: './tests',
  timeout: 90_000,
  expect: { timeout: 15_000 },
  // 旅程会写入真实数据，串行执行，避免并发互相干扰
  fullyParallel: false,
  workers: 1,
  // 不重试：旅程每跑一次就插入一条问题，重试会让「一次 npm test 出现两条数据」；
  // 演示时更不该出现「第一次红、重试才绿」——那说明系统不稳，只是被重试掩盖。
  // 偶发失败的排查成本，低于掩盖不稳定的代价。
  retries: 0,
  reporter: [
    ['list'],
    ['html', { outputFolder: 'playwright-report', open: 'never' }],
  ],
  use: {
    baseURL: process.env.E2E_BASE_URL ?? 'http://localhost:5173',
    viewport: { width: 1280, height: 800 },
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
    locale: 'zh-CN',
  },
  projects: [{ name: 'chromium', use: { ...devices['Desktop Chrome'] } }],
  // 本地跑：自动拉起前端 dev server；指定 E2E_BASE_URL（如 CI 里指向 compose 的 80 端口）时不再启动
  webServer: process.env.E2E_BASE_URL
    ? undefined
    : {
        command: 'npm run dev',
        cwd: '../frontend',
        url: 'http://localhost:5173',
        reuseExistingServer: true,
        timeout: 120_000,
      },
})
