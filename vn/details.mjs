// 改市集的作品分類（完成度、題材、玩法、時長）。用已登入的 Chrome（9333）。先存備份，只換這四欄再整份送回，讀回比對。用法：node vn/details.mjs
import { createRequire } from 'module'; import fs from 'fs'; const { chromium } = createRequire(process.env.HOME + '/larch-preview/')('playwright-core');
const R = JSON.parse(fs.readFileSync(new URL('./publish_response.json', import.meta.url))).response, id = R.game.id; if (!id) throw Error('沒有市集 id');
const want = { progress: 'complete', genres: ['mystery', 'comedy', 'healing'], formats: ['story'], duration: 'hour' };
const b = await chromium.connectOverCDP('http://localhost:9333'), p = await b.contexts()[0].newPage(); await p.goto('https://larch.ink/');
const get = () => p.evaluate(async id => (await fetch('/api/marketplace/' + id)).json(), id).then(x => x.game || x); const g = await get();
if (g.title !== '提拉米蘇格拉底') throw Error('不是本作：' + g.title); fs.writeFileSync(new URL('./backup_details.json', import.meta.url), JSON.stringify(g, null, 1));
const body = {}; for (const k of ['title', 'description', 'coverUrl', 'remixable', 'aiParts', 'aiUsage', 'screenshots', 'credits']) if (g[k] !== undefined) body[k] = g[k];
body.relatedWorks = (g.relatedWorks || []).map(x => ({ id: x.id, relation: x.relation })); Object.assign(body, want);
console.log(await p.evaluate(async ([id, body]) => { const r = await fetch('/api/marketplace/' + id + '/details', { method: 'PATCH', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }); return r.status + ' ' + (await r.text()).slice(0, 200); }, [id, body]));
const z = await get(); for (const k of Object.keys(body)) if (JSON.stringify(z[k]) !== JSON.stringify(body[k])) console.log('不一樣', k, JSON.stringify(z[k])?.slice(0, 200)); console.log(Object.fromEntries(Object.keys(want).map(k => [k, z[k]])), z.aiUsage, (z.screenshots || []).length); await p.close(); process.exit(0);
