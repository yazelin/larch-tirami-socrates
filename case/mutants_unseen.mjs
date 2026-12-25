// 第二組埋錯：規則定稿之後才出的題，用來看規則是不是只認得第一組。每次在正確的整案裡放一個作者真的會寫錯的地方，看 mycelium 抓不抓得到。node case/mutants.mjs；MYCELIUM=<路徑> 可換版本比較
import path from 'node:path'; import os from 'node:os'; import fs from 'node:fs'; import { rows, open, load } from './build_case.mjs';
const AU = ['public'], add = (d) => (L) => { L.push({ type: 'remember', data: { audience: 'public', ...d } }); }, say = (w, f, at) => add({ subjectId: '@' + w, predicate: '說', objectFact: '@' + f, validFrom: at });
const at = (w, p, a, b) => add({ subjectId: '@' + w, predicate: '在', objectEntity: '@p' + p, validFrom: a, validTo: b });
const drop = (t) => (L) => { const n = L.length; for (let i = L.length - 1; i >= 0; i--) if (t(L[i].data)) L.splice(i, 1); if (n === L.length) throw Error('變異沒有改到東西'); };
const shown = (...o) => drop((d) => d.predicate === '揭露' && o.includes((d.objectEntity || d.objectFact || '').slice(1)));
const edit = (id, x) => (L) => { const r = L.find((l) => l.data.factId === '@' + id); if (!r) throw Error('沒有 ' + id); Object.assign(r.data, x); };
const unit = (id, x) => (L) => { const r = L.find((l) => l.data.unitId === '@' + id); if (!r) throw Error('沒有場次 ' + id); x(r.data); };
export const MUT = [
 ['老闆昏迷著，卻列在半夜鹹粥那場的在場名單', unit('N4', (d) => d.present.push('@白'))],
 ['高文彬在加油站，卻列在折紙盒那場的在場名單', unit('N3', (d) => d.present.push('@高'))],
 ['同一個時間的天氣寫成下大雨，又寫成整晚晴天', add({ subjectId: '@p天井', predicate: '天氣', objectText: '整晚都是晴天，沒有下雨', validFrom: 't0035' })],
 ['宗翰欠的錢寫了兩個數字', add({ subjectId: '@翰', predicate: '欠', objectText: '朋友三百萬', validFrom: 't2000' })],
 ['鹹粥的照片在拍下之前就給讀者看了', (L) => { for (const l of L) if (l.data.predicate === '揭露' && l.data.objectEntity === '@i照') l.data.subject.id = '@N2'; }],
 ['同一件證物又支持又反駁同一個說法', add({ subjectId: '@i傘', predicate: '支持', objectFact: '@c傘', validFrom: 't0730' })],
 ['洪警員在自己不在場的那一場說出供詞', (L) => { const r = L.find((l) => l.data.factId === '@sc不吃'); r.data.subjectId = '@高'; r.data.validFrom = 't2300'; }],
 ['老闆的紙條在他還沒發現少券之前就寫好了', edit('f少券', { validFrom: 't1100' })],
 ['伏筆收了，可是從來沒有埋過', drop((d) => d.predicate === '埋於' && d.subjectId === '@h剛')],
 ['霞姨在還沒拉扯之前就知道老闆摔了', edit('k1', { validFrom: 't2100' })],
];
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'tirami-')); const run = (f, i) => { const L = rows(); f?.(L); const s = open(path.join(tmp, String(i))); try { load(s, L); const u = s.db.prepare("SELECT id FROM units WHERE title LIKE 'EA %'").get().id; const th = s.openThreads('tirami', { unitId: u, audiences: AU }); return { issues: s.caseCheck('tirami', { audiences: AU }).issues.map((x) => x.text), open: th.open.filter((t) => t.state !== 'close').map((x) => x.text) }; } catch (e) { return { err: e.message.split('\n')[0] }; } finally { s.close(); } };
const base = run(null, 'base'); if (base.err) throw Error(base.err); console.log(`正確版誤報：${base.issues.length + base.open.length}`, base.issues, base.open); let hit = 0;
MUT.forEach(([n, f], i) => { const r = run(f, i); const got = r.err ? '匯入時擋下：' + r.err : [...r.issues.filter((x) => !base.issues.includes(x)), ...r.open.filter((x) => !base.open.includes(x)).map((x) => '伏筆：' + x)][0]; if (got) hit++; console.log(`${got ? '抓到' : '漏掉'}｜${n}｜${(got || '').slice(0, 110)}`); });
console.log(`成績：${hit}／${MUT.length}`); fs.rmSync(tmp, { recursive: true, force: true });
