// 埋錯測試：每次在正確的整案裡放一個作者真的會寫錯的地方，看 mycelium 抓不抓得到。node case/mutants.mjs；MYCELIUM=<路徑> 可換版本比較
import path from 'node:path'; import os from 'node:os'; import fs from 'node:fs'; import { rows, open, load } from './build_case.mjs';
const AU = ['public'], add = (d) => (L) => { L.push({ type: 'remember', data: { audience: 'public', ...d } }); }, say = (w, f, at) => add({ subjectId: '@' + w, predicate: '說', objectFact: '@' + f, validFrom: at });
const at = (w, p, a, b) => add({ subjectId: '@' + w, predicate: '在', objectEntity: '@p' + p, validFrom: a, validTo: b });
const drop = (t) => (L) => { const n = L.length; for (let i = L.length - 1; i >= 0; i--) if (t(L[i].data)) L.splice(i, 1); if (n === L.length) throw Error('變異沒有改到東西'); };
const shown = (...o) => drop((d) => d.predicate === '揭露' && o.includes((d.objectEntity || d.objectFact || '').slice(1)));
const edit = (id, x) => (L) => { const r = L.find((l) => l.data.factId === '@' + id); if (!r) throw Error('沒有 ' + id); Object.assign(r.data, x); };
export const MUT = [
 ['霞姨同時在廚房煮粥、在鐵梯上', at('霞', '廚房', 't2320', 't0035')], ['高文彬去加油站的時候，又寫他在前廳折紙盒', at('高', '前廳', 't2320', 't0035')],
 ['黑傘掛在天井，同一時間又在工作室', (L) => { at('i傘', '天井', 't2000', 't1000')(L); at('i傘', '工作室', 't0106', 't0730')(L); }],
 ['老闆昏迷時在一點說了話', say('白', 'f十一', 't0106')], ['老闆昏迷時知道宗翰藏了紙條', add({ subjectId: '@白', stance: 'known', objectFact: '@f藏紙', validFrom: 't0540' })],
 ['我在清晨就說出何師傅嚐不出味道（十點才知道）', say('我', 'f失味', 't0540')], ['宗翰在早上說出霞姨搶簿子（中午才知道）', say('翰', 'f推', 't0730')],
 ['洪警員在事情發生之前就知道', add({ subjectId: '@洪', stance: 'known', objectFact: '@f藏紙', validFrom: 't2300' })],
 ['前因後果繞成一圈', add({ subjectId: '@e鹽', predicate: '導致', objectEntity: '@e查', validFrom: 't2300' })],
 ['忘了讓讀者看到紙角和紙條', shown('i角', 'i紙')], ['忘了讓讀者看到毛線', shown('i毛')], ['忘了交代宗翰藏紙條', shown('f藏紙')], ['忘了揭曉第三批為什麼是鹹的', shown('f鹽')],
 ['兇手揭曉前沒有任何線索', shown('i照', 'i傘', 'i毛')], ['忘了收「兩碗」的伏筆', drop((d) => d.predicate === '收於' && d.subjectId === '@h兩碗')],
 ['伏筆還沒埋就先收了', (L) => { for (const l of L) if (l.data.subjectId === '@h碗') l.data.object.id = l.data.predicate === '收於' ? '@N2' : '@F1'; }],
 ['謊話說成在事實成立之前就被拆穿：結束時間早於開始', edit('f出門', { validTo: 't2100' })],
 ['同一個人對同一件事又知道又不知道', add({ subjectId: '@我', stance: 'known', objectFact: '@f推', validFrom: 't2350' })],
 ['在場的人寫成一般事實，沒寫進場次', add({ subject: { kind: 'unit', id: '@N4' }, predicate: '在場', objectEntity: '@蘇' })], ['紅線寫成人物的一般事實', add({ subjectId: '@貓', predicate: '規則', objectText: '不能碰巧克力', validFrom: 't2000' })],
];
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'tirami-')); const run = (f, i) => { const L = rows(); f?.(L); const s = open(path.join(tmp, String(i))); try { load(s, L); const u = s.db.prepare("SELECT id FROM units WHERE title LIKE 'EA %'").get().id; const th = s.openThreads('tirami', { unitId: u, audiences: AU }); return { issues: s.caseCheck('tirami', { audiences: AU }).issues.map((x) => x.text), open: th.open.filter((t) => t.state !== 'close').map((x) => x.text) }; } catch (e) { return { err: e.message.split('\n')[0] }; } finally { s.close(); } };
const base = run(null, 'base'); if (base.err) throw Error(base.err); console.log(`正確版誤報：${base.issues.length + base.open.length}`, base.issues, base.open); let hit = 0;
MUT.forEach(([n, f], i) => { const r = run(f, i); const got = r.err ? '匯入時擋下：' + r.err : [...r.issues.filter((x) => !base.issues.includes(x)), ...r.open.filter((x) => !base.open.includes(x)).map((x) => '伏筆：' + x)][0]; if (got) hit++; console.log(`${got ? '抓到' : '漏掉'}｜${n}｜${(got || '').slice(0, 110)}`); });
console.log(`成績：${hit}／${MUT.length}`); fs.rmSync(tmp, { recursive: true, force: true });
