// 《提拉米蘇格拉底》整案真相 → mycelium。用法：node case/build_case.mjs [--fresh]；資料在 case/store/（不進版控）
import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import { pathToFileURL, fileURLToPath } from 'node:url';
const M = path.join(process.env.MYCELIUM || path.join(os.homedir(), 'mycelium'), 'core/');
const { openStore } = await import(pathToFileURL(M + 'store.mjs')); const { importStory } = await import(pathToFileURL(M + 'import.mjs'));
const HERE = path.dirname(fileURLToPath(import.meta.url));
export const TIMES = [['t2000','晚上八點'],['t2100','九點'],['t2300','十一點'],['t2320','十一點二十'],['t2350','十一點五十'],['t0035','十二點三十五'],['t0050','十二點五十'],['t0106','一點零六'],['t0140','一點四十'],['t0540','清晨五點四十'],['t0650','六點五十'],['t0730','七點半'],['t1000','十點'],['t1100','十一點（上午）'],['later','後來']];
export function rows() {
  const L = []; const A = { audience: 'public' };
  const ent = (id, type, name, summary) => L.push({ type: 'create_entity', data: { entityId: '@' + id, type, name, ...(summary ? { summary } : {}) } });
  const R = (id, s, p, o, from, x = {}) => { const d = { ...A, ...(id ? { factId: '@' + id } : {}), subjectId: '@' + s, ...(p ? { predicate: p } : {}), validFrom: from, ...x };
    if (o?.startsWith('#')) d.objectFact = '@' + o.slice(1); else if (o?.startsWith('@')) d.objectEntity = o; else d.objectText = o; L.push({ type: 'remember', data: d }); };
  ent('我','person','工讀生','敘事者，第一天到店裡上班，替失聲的蘇格開口問話');
  ent('蘇','person','蘇格','甜點店老闆，外號蘇格拉底，只問問題；這兩天喉嚨發炎不能講話，用點菜單寫字');
  ent('貓','animal','提拉米','蘇格的貓，肚子奶油白、背上可可色');
  ent('白','person','白振聲','白鴿洋菓子老闆，六十八歲'); ent('何','person','何順','師傅，六十一歲，在白鴿三十多年');
  ent('翰','person','白宗翰','老闆的兒子，三十六歲'); ent('高','person','高文彬','原料商，四十五歲'); ent('霞','person','林秀霞','會計，五十九歲，大家叫霞姨'); ent('洪','person','洪警員','派出所員警');
  for (const n of ['白鴿','前廳','天井','工作室','廚房','辦公室','加油站','停車場','醫院']) ent('p' + n, 'place', n === '白鴿' ? '白鴿洋菓子' : n);
  for (const n of ['前廳','天井','工作室','廚房','辦公室','停車場']) R(null, 'p' + n, '位於', '@p白鴿', 't2000');
  for (const [i, n] of [['i鹹','第三批提拉米蘇'],['i傘','老闆的黑傘'],['i紙','寫著「少六百」的紙條'],['i票','加油站發票'],['i簿','餅券登記簿'],['i標','標籤機的列印時間'],['i照','鹹粥的照片'],['i濕','貨車底下的濕地'],['i角','白宗翰口袋露出的紙角'],['i毛','鐵梯扶手上的紫褐色毛線'],['i券','餅券一疊，3401 到 4000 號'],['i罐','兩個一樣的白罐子']]) ent(i, 'item', n);
  ent('e挪','event','霞姨偷賣餅券'); ent('e查','event','老闆發現餅券少了六百張'); ent('e拉','event','鐵梯上拉扯登記簿'); ent('e摔','event','老闆摔下鐵梯'); ent('e沒','event','一點沒人去試吃'); ent('e鹽','event','第三批把鹽當成糖');
  ent('h碗','thread','七份鹹粥裡有一份是貓的'); ent('h兩碗','thread','老闆交代鹹粥留兩碗'); ent('h剛','thread','「剛剛好」這句話');
  L.push({ type: 'create_unit', data: { unitId: '@作', kind: 'work', title: '提拉米蘇格拉底' } });
  const U = [['P1','招牌少一個蘇','t2000',['我','蘇']],['N1','白鴿的晚上','t2000',['我','蘇','白','何','翰','高','霞']],['N2','剛剛好','t2300',['我','蘇','白','何']],['N3','折紙盒','t2320',['我','蘇','翰']],['N4','半夜的鹹粥','t0106',['我','霞']],['M1','鐵梯下面','t0540',['我','蘇','翰','何','高','霞','洪']],['M2','鹹的','t0650',['我','蘇']],['H1','天井','t0730',['我','蘇','翰']],['H2','停車場','t0730',['我','蘇','高']],['H3','辦公室','t0730',['我','蘇','霞']],['H4','工作室','t1000',['我','蘇','何']],['H5','嚐不出來的師傅','t1000',['我','蘇','何']],['D1','重排昨天晚上','t1000',['我','蘇']],['F1','七份','t1100',['我','蘇','霞','洪','翰','何']],['EA','結局：剛剛好','later',['我','蘇','白','何','翰']]];
  for (const [u, t, tm, who] of U) L.push({ type: 'create_unit', data: { unitId: '@' + u, parent: '@作', kind: '場', title: `${u} ${t}`, timeFrom: tm, present: who.map((w) => '@' + w) } });
  // 規則
  ent('r問','rule','蘇格只問問題','破案前只寫問句，不寫答案；開口說的第一句直述句留到結局'); R(null,'r問','適用於','@蘇','t2000');
  ent('r貓','rule','貓能吃的東西','貓不能吃提拉米蘇（咖啡、巧克力對貓有毒），只吃沒加鹽的水煮魚'); R(null,'r貓','適用於','@貓','t2000');
  // 行蹤（真相）
  const at = (w, p, a, b) => R(null, w, '在', '@p' + p, a, b ? { validTo: b } : {});
  at('白','前廳','t2000','t2100'); at('白','工作室','t2100','t2320'); at('白','辦公室','t2320','t2350'); at('白','天井','t2350','t0650'); at('白','醫院','t0650','later');
  at('何','工作室','t2100','t0540'); at('翰','前廳','t2000','t0050'); at('翰','工作室','t0050','t0106'); 
  at('高','前廳','t2000','t2320'); at('高','加油站','t2320','t0035'); at('高','停車場','t0050','t0106');
  at('霞','前廳','t2000','t2320'); at('霞','辦公室','t2320','t2350'); at('霞','天井','t2350','t0035'); at('霞','廚房','t0050','t0540');
  at('我','前廳','t2000','t2300'); at('我','工作室','t2300','t2320'); at('我','前廳','t2320','t0050'); at('我','廚房','t0050','t0140'); at('蘇','前廳','t2320','t0540');
  // 真相
  R('f十一','白','試吃過','第二批，說剛剛好','t2300'); R('f失味','何','身體狀況','春天生病後聞不到也嚐不出味道','t2000');
  R('f代嚐','白','替何師傅保密','每一批都親自過去替何師傅嚐味道','t2000');
  R('f兩碗','白','交代','半夜的鹹粥留兩碗給他，每年趕工都這樣','t2000');
  R('f賣券','霞','偷賣','六百張餅券給高文彬','t2000'); R('f少券','白','發現','餅券登記簿少了六百張，打算隔天早上問清楚','t2300');
  R('f欠債','翰','欠','朋友合夥開民宿賠掉的六百萬','t2000');
  R('f推','霞','害老闆摔下鐵梯','兩人在鐵梯上搶登記簿，老闆踩空','t2350'); R('f不救','霞','沒有求救','叫了一聲沒有回應，就回去煮粥','t2350');
  R('f昏','白','昏迷','摔下鐵梯以後就叫不醒，第九天才醒','t2350',{ validTo: 'later' });
  R('f沒去','白','沒有去試吃','第三批，因為人已經倒在天井','t0106'); R('f等','何','等老闆','從一點等到一點四十，才自己憑感覺調第三批','t0140');
  R('f鹽','何','調錯','第三批把鹽當成糖','t0140'); R('f下雨','p天井','天氣','十二點三十五分開始下大雨','t0035');
  R('f出門','高','偷偷出門','十一點二十到十二點三十五開車去加油站旁交貨，把餅券轉賣給別人','t2320');
  R('f藏紙','翰','藏起來','父親口袋裡那張寫著「少六百」的紙條','t0540');
  R('f七份','霞','煮了','七份：六碗給人，一碟水煮魚給貓，沒有老闆的','t0106');
  // 因果
  for (const [a, b, t] of [['e挪','e查','t2300'],['e查','e拉','t2350'],['e拉','e摔','t2350'],['e摔','e沒','t0106'],['e沒','e鹽','t0140']]) R(null, a, '導致', '@' + b, t);
  // 謊話
  const claim = (id, who, pred, txt, t, truth, sayAt, speaker) => { R(id, who, pred, txt, t, { stance: 'claim', contradicts: '@' + truth }); R('s' + id, speaker, '說', '#' + id, sayAt); };
  claim('c一點','白','去試吃','一點過來試了第三批，說剛剛好','t0106','f沒去','t0540','何');
  claim('c傘','白','撐傘過去','雨大，老闆撐著他的黑傘去工作室','t0106','f沒去','t0730','霞');
  claim('c沒拿','翰','沒拿','父親身上沒有任何東西','t0540','f藏紙','t0540','翰');
  claim('c沒出','高','沒出門','整晚都在車上睡覺','t2320','f出門','t0540','高');
  claim('c意外','白','自己滑倒','一點以後下雨天滑，老闆自己摔下鐵梯','t0106','f推','t0540','洪');
  claim('c不吃','白','不吃粥','老闆說今年不吃粥','t0106','f兩碗','t1100','霞');
  claim('c沒下樓','霞','沒下樓','十一點多到十二點半都在辦公室','t2350','f推','t0730','霞');
  claim('c數量','霞','餅券數量','餅券的數量都對','t2300','f賣券','t0730','霞');
  // 誰知道
  const mind = (id, w, st, f, t) => R(id, w, null, '#' + f, t, { stance: st });
  mind('k1','霞','known','f推','t2350'); mind('k2','何','known','f失味','t2000'); mind('k3','白','known','f失味','t2000'); mind('k4','霞','known','f沒去','t0106'); mind('k5','何','known','f沒去','t0140');
  mind('k6','高','known','f賣券','t2000'); mind('k7','翰','suspects','c沒拿','t0540');
  const learn = (w, f, un, t) => { mind(`u${w}${f}`, w, 'unaware', f, un); L.push({ type: 'supersede', data: { oldFactId: `@u${w}${f}`, at: t, fact: { ...A, stance: 'known', objectFact: '@' + f } } }); };
  learn('我','f推','t2350','t1100'); learn('我','f失味','t2000','t1000'); learn('我','f沒去','t0106','t1000'); learn('我','f鹽','t0140','t0650'); learn('我','f出門','t2320','t0730'); learn('我','f藏紙','t0540','t0730'); learn('翰','f推','t2350','t1100'); learn('何','f推','t2350','t1100'); learn('何','f鹽','t0140','t1000');
  mind('b洪','洪','believed','c意外','t0540'); L.push({ type: 'supersede', data: { oldFactId: '@b洪', at: 't1100', fact: { ...A, stance: 'known', objectFact: '@f推' } } });
  // 證據
  const ev = (id, i, how, f, t) => R(id, i, how, '#' + f, t);
  ev('v鹹','i鹹','支持','f沒去','t0650'); ev('v鹹2','i鹹','支持','f失味','t0650'); ev('v鹹3','i鹹','反駁','c一點','t0650'); ev('v傘','i傘','反駁','c傘','t0730'); ev('v傘2','i傘','支持','f推','t0730');
  ev('v紙','i紙','支持','f少券','t0730'); ev('v紙2','i紙','支持','f藏紙','t0730'); ev('v濕','i濕','支持','f出門','t0540'); ev('v角','i角','反駁','c沒拿','t0540'); ev('v角2','i角','支持','f藏紙','t0540'); ev('v票','i票','支持','f出門','t0730'); ev('v簿','i簿','支持','f賣券','t0730'); ev('v標','i標','支持','f等','t0730'); ev('v照','i照','支持','f推','t0106'); ev('v毛','i毛','反駁','c沒下樓','t0730'); ev('v毛2','i毛','支持','f推','t0730'); ev('v券','i券','支持','f賣券','t0730'); ev('v鹹4','i鹹','支持','f鹽','t0650'); ev('v罐','i罐','支持','f鹽','t0730'); ev('v照2','i照','支持','f七份','t0106');
  // 讀者看到什麼
  const show = (u, ...os) => { for (const o of os) L.push({ type: 'remember', data: { ...A, subject: { kind: 'unit', id: '@' + u }, predicate: '揭露', ...(o.startsWith('i') ? { objectEntity: '@' + o } : { objectFact: '@' + o }) } }); };
  show('N1','f兩碗'); show('N2','f十一'); show('N3','f下雨'); show('N4','i照'); show('M1','i濕','i角','c一點','c意外','c沒拿','c沒出'); show('M2','i鹹'); show('H1','i傘','i毛','i紙','f藏紙','f欠債'); show('H2','i票','i券','f出門'); show('H3','i簿','c傘','c沒下樓','c數量'); show('H4','i標','i罐'); show('H5','f失味','f代嚐','f沒去','f等','f鹽'); show('F1','c不吃','f推','f不救','f賣券','f少券','f七份');
  // 伏筆
  const th = (h, a, b) => { for (const [p, u] of [['埋於', a], ['收於', b]]) L.push({ type: 'remember', data: { ...A, subjectId: '@' + h, predicate: p, object: { kind: 'unit', id: '@' + u } } }); };
  th('h碗','N4','F1'); th('h兩碗','N1','F1'); th('h剛','N2','EA');
  // 支線：沒有追問何師傅
  L.push({ type: 'create_route', data: { routeId: '@B', name: '沒有問出口', forkAt: 't1000' } });
  L.push({ type: 'create_unit', data: { unitId: '@EB', parent: '@作', kind: '場', title: 'EB 結局：沒有問出口', timeFrom: 'later', route: '@B', present: ['@我','@蘇','@霞'] } });
  return L;
}
export function open(dir) { fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const s = openStore({ dbPath: path.join(dir, 'm.db'), opsDir: path.join(dir, 'ops'), autoCommit: false });
  s.createSpace({ id: 'tirami', name: '提拉米蘇格拉底', kind: 'story', timeAxis: 'chapter', chapters: TIMES.map(([id, label]) => ({ id, label })) }); return s; }
export const load = (s, L) => importStory(s, 'tirami', L.map((x) => JSON.stringify(x)).join('\n'), { label: '整案真相' });
if (process.argv[1] === fileURLToPath(import.meta.url)) { const s = open(path.join(HERE, 'store')); const r = load(s, rows()); console.log(`寫入 ${r.written} 筆`); console.log(s.caseCheck('tirami', { audiences: ['public'] }).text);
  for (const id of process.argv.slice(2)) { const u = s.db.prepare("SELECT id FROM units WHERE title LIKE ?").get(id + ' %').id; console.log('\n=====', id); console.log(s.sceneBrief('tirami', { unitId: u, audiences: ['public'] }).text); } s.close(); }
