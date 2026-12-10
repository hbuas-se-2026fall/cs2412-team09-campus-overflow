#!/usr/bin/env node
/**
 * Markdown → PDF（A4，中文排版）
 *
 * 为什么不用 Word：本机 Word/WPS 的 COM 被安全策略禁用，且 md→docx 会产生第二份源文件。
 * 这里用 Chromium 直接打印，源头始终只有 markdown。
 *
 * 用法：
 *   node tools/md2pdf.mjs <输入.md> <输出.pdf>
 *
 * 依赖（在 e2e/ 下）：marked、playwright
 */

import { chromium } from 'playwright'
import { marked } from 'marked'
import { readFile, writeFile } from 'node:fs/promises'
import path from 'node:path'

const [input, output] = process.argv.slice(2)
if (!input || !output) {
  console.error('用法: node tools/md2pdf.mjs <输入.md> <输出.pdf>')
  process.exit(1)
}

const md = await readFile(input, 'utf8')
// 页眉标题按文件名推导，避免每份材料都改脚本
const docTitle = path.basename(input, '.md').replace(/^D(\d+)-/, 'D$1 · ')

// 去掉文件开头的 H1（PDF 用页眉承载标题，避免与封面重复）
const body = marked.parse(md, { gfm: true, breaks: false, headerIds: false, mangle: false })

const CSS = `
@page { size: A4; margin: 20mm 18mm 18mm 18mm; }

:root {
  --ink: #1a1a1a;
  --muted: #666;
  --line: #d8d8d8;
  --accent: #1f4e79;
}

html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }

body {
  font-family: "Microsoft YaHei", "微软雅黑", "SimSun", "宋体", sans-serif;
  font-size: 10.5pt;
  line-height: 1.65;
  color: var(--ink);
  margin: 0;
  /* 长串标识符（仓库路径、错误码）不换行会把整页撑宽 */
  overflow-wrap: break-word;
  word-break: break-word;
}

h1, h2, h3, h4 { color: var(--accent); font-weight: 600; line-height: 1.35; break-after: avoid; }
h1 { font-size: 18pt; margin: 0 0 10pt; border-bottom: 2px solid var(--accent); padding-bottom: 6pt; }
h2 { font-size: 14pt; margin: 16pt 0 8pt; padding-left: 6pt; border-left: 4px solid var(--accent); }
h3 { font-size: 12pt; margin: 12pt 0 6pt; }
h4 { font-size: 11pt; margin: 10pt 0 4pt; color: #333; }

p { margin: 0 0 6pt; text-align: justify; }
ul, ol { margin: 0 0 6pt; padding-left: 18pt; }
li { margin: 2pt 0; }

/* 表格：整表尽量不跨页，表头重复 */
table {
  width: 100%;
  border-collapse: collapse;
  margin: 8pt 0 10pt;
  font-size: 9pt;
  break-inside: auto;
}
thead { display: table-header-group; }
tr { break-inside: avoid; }
th, td { border: 1px solid var(--line); padding: 4pt 6pt; text-align: left; vertical-align: top;
  word-break: break-word; overflow-wrap: anywhere; }
th { background: #f2f6fa; font-weight: 600; }
/* 首列多为短标签，不换行可避免「端到端测 / 试」这类断词 */
td:first-child, th:first-child { white-space: nowrap; }
tbody tr:nth-child(even) { background: #fafbfc; }

code {
  font-family: Consolas, "Courier New", monospace;
  font-size: 9pt;
  background: #f3f3f3;
  padding: 1pt 3pt;
  border-radius: 2pt;
}
pre {
  background: #f7f7f7;
  border: 1px solid var(--line);
  border-left: 3px solid var(--accent);
  padding: 8pt 10pt;
  margin: 8pt 0;
  white-space: pre-wrap;   /* 长代码行换行，而不是溢出页面 */
  overflow-wrap: anywhere;
  break-inside: avoid;
}
pre code { background: none; padding: 0; font-size: 8.5pt; line-height: 1.5; }

blockquote {
  margin: 8pt 0;
  padding: 6pt 10pt;
  background: #f8f9fb;
  border-left: 3px solid #b9c7d6;
  color: #333;
  break-inside: avoid;
}
blockquote p { margin: 2pt 0; }

hr { border: none; border-top: 1px solid var(--line); margin: 12pt 0; }

a { color: var(--accent); text-decoration: none; }

/* 报告首段（元信息）弱化处理 */
strong { font-weight: 600; }
`

const html = `<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<title>${path.basename(input, '.md')}</title><style>${CSS}</style></head>
<body>${body}</body></html>`

const htmlPath = output.replace(/\.pdf$/, '.html')
await writeFile(htmlPath, html, 'utf8')

const browser = await chromium.launch()
const page = await browser.newPage()
await page.goto('file://' + path.resolve(htmlPath), { waitUntil: 'load' })
await page.emulateMedia({ media: 'print' })

await page.pdf({
  path: output,
  format: 'A4',
  printBackground: true,
  displayHeaderFooter: true,
  headerTemplate: `<div style="font-size:8pt;color:#888;width:100%;padding:0 18mm;
    font-family:'Microsoft YaHei';display:flex;justify-content:space-between;">
    <span>${docTitle}</span><span>CampusOverflow · Team 09</span></div>`,
  footerTemplate: `<div style="font-size:8pt;color:#888;width:100%;padding:0 18mm;
    font-family:'Microsoft YaHei';display:flex;justify-content:space-between;">
    <span>公开版 · 2026-12-10</span>
    <span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>`,
  margin: { top: '22mm', bottom: '18mm', left: '18mm', right: '18mm' },
})

await browser.close()
console.log(`PDF 已生成: ${output}`)
console.log(`中间 HTML: ${htmlPath}（可直接浏览器打开核对）`)
