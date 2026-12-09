import { defineConfig, devices } from '@playwright/test'

/**
 * CampusOverflow 端到端测试配置。
 *
 * 前置条件（测试脚本不负责启动后端）：
 *   1. MySQL 已启动
 *   2. 后端在 8080 运行（IDE 里 Run CampusOverflowApplication，或 java -jar ...）
 *   3. 数据库里有演示数据（dev profile 的 DemoDataSeeder）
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
  retries: 1,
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
  webServer: {
    command: 'npm run dev',
    cwd: '../frontend',
    url: 'http://localhost:5173',
    reuseExistingServer: true,
    timeout: 120_000,
  },
})
