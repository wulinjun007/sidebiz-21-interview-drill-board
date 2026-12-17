// t2_bank.mjs — 题库内容检查：分类覆盖、答案位置分布、引用事实与抓取原文对得上、无公司名/真题字样
import { createRequire } from 'module';
import fs from 'fs';
const require = createRequire(import.meta.url);
const B = require('../data/bank.js');
const SRC = JSON.parse(fs.readFileSync(new URL('../samples/sources.json', import.meta.url)));
let pass = 0, fail = 0; const out = [];
const ok = (name, cond, info = '') => { cond ? pass++ : fail++; out.push((cond ? 'PASS ' : 'FAIL ') + name + (cond ? '' : '  ' + info)); };
const Q = B.questions;
ok('题量在 30–50', Q.length >= 30 && Q.length <= 50, Q.length);
for (const c of B.categories) { const n = Q.filter(q => q.cat === c.id).length; ok('分类 ' + c.name + ' ≥ 6 题', n >= 6, n); }
for (const t of ['single', 'multi', 'open']) ok('题型 ' + t + ' 至少 5 题', Q.filter(q => q.type === t).length >= 5, Q.filter(q => q.type === t).length);
const pos = [0, 0, 0, 0]; Q.filter(q => q.type === 'single').forEach(q => pos[q.answer]++);
const singles = Q.filter(q => q.type === 'single').length;
ok('单选正确答案位置分布：任一位置 ≤ 40%', Math.max(...pos) / singles <= 0.4, 'A/B/C/D=' + pos.join('/'));
const banned = /(腾讯|网易|米哈游|字节|阿里|华为|比亚迪|蔚来|理想汽车|小鹏|特斯拉|宝马|奔驰|真题|原题|题库来源)/;
ok('题干/选项不出现公司名或“真题”字样', !Q.some(q => banned.test(q.stem + (q.options || []).join('') + q.explain)), Q.filter(q => banned.test(q.stem + (q.options || []).join('') + q.explain)).map(q => q.id).join(','));
const ex = id => (SRC.sources.find(s => s.id === id) || {}).excerpt || '';
const facts = [
  ['H01', 'nhtsa-2013', ['2 秒', '12 秒'], ['2 seconds', '12 seconds']],
  ['H05', 'wcag22-contrast', ['4.5:1'], ['4.5:1']],
  ['H02', 'wcag22-target', ['24×24'], ['24 by 24']],
  ['G10', 'wcag22-color', ['1.4.1'], ['Color is not used as the only visual means']],
  ['M02', 'nng-heuristics', ['User control and freedom'], ['User Control and Freedom']],
];
for (const [qid, sid, inQ, inSrc] of facts) {
  const q = Q.find(x => x.id === qid);
  ok(qid + ' 引用 ' + sid, q.source === sid, q.source);
  const text = q.stem + (q.options || []).join('') + q.explain;
  ok(qid + ' 题中写到 ' + inQ.join('、'), inQ.every(s => text.includes(s)));
  ok(qid + ' 抓取原文含 ' + inSrc.join('、'), inSrc.every(s => ex(sid).includes(s)));
}
const cited = Q.filter(q => q.source).map(q => q.id);
ok('所有引用题都在 sources.json 有原文摘录', cited.every(id => ex(Q.find(q => q.id === id).source).length > 50), cited.join(','));
console.log(out.join('\n'));
console.log('t2: ' + pass + '/' + (pass + fail) + ' 通过');
process.exitCode = fail ? 1 : 0;
fs.writeFileSync(new URL('./t2_result.json', import.meta.url), JSON.stringify({ pass, total: pass + fail, lines: out }, null, 1));
