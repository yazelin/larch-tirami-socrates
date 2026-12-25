// 拍標題畫面（藏按鈕）當縮圖與商店封面。用法：node tools/title_shot.mjs <預覽網址> <輸出.png>
import { createRequire } from 'module'; const { chromium } = createRequire(process.env.HOME + '/larch-preview/')('playwright-core');
const b = await chromium.launch({ executablePath: '/opt/google/chrome/chrome' }), p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
await p.goto(process.argv[2]); await p.waitForTimeout(9000);
for (const f of p.frames()) await f.evaluate(() => { if ([...document.querySelectorAll('button')].some(x => x.textContent.trim() === '開始')) document.querySelectorAll('button').forEach(x => { x.style.visibility = 'hidden'; }); }).catch(() => {});
await p.evaluate(() => [...document.querySelectorAll('body *')].forEach(e => { if (/白板/.test(e.textContent) && /素材庫/.test(e.textContent) && e.getBoundingClientRect().height < 90) e.style.display = 'none'; })); await p.waitForTimeout(500); await p.screenshot({ path: process.argv[3] }); await b.close();
