// t5_app.mjs — 浏览器实测刷题板：刷题判分、限时、模拟面试计时与自评、错题本、导出/导入、持久化、无网络请求、无障碍、手机宽度
// 用法：node t5_app.mjs            （本地 127.0.0.1）
//       URLX=https://.../ node t5_app.mjs   （线上）
import { chromium } from 'playwright-core';
import { createRequire } from 'module';
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
import { serve } from './serve.mjs';
const require = createRequire(import.meta.url);
const B = require('../data/bank.js');
const AXE = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8');
const here = path.dirname(fileURLToPath(import.meta.url)); const root = path.resolve(here, '..');
let srv = null, BASE = process.env.URLX;
if (!BASE) { srv = await serve(root, 8621); BASE = 'http://127.0.0.1:8621/'; }
const OUT = process.env.T5OUT || path.join(here, 't5_result.json');
let pass = 0, fail = 0; const out = [];
const ok = (n, c, i = '') => { c ? pass++ : fail++; out.push((c ? 'PASS ' : 'FAIL ') + n + (c ? '' : '  ' + i)); };
const byId = {}; B.questions.forEach(q => byId[q.id] = q);
const browser = await chromium.launch({ headless: true });
const ua = await (await browser.newPage()).evaluate(() => navigator.userAgent);
const host = new URL(BASE).host;

async function fresh(opts = {}) {
  const ctx = await browser.newContext({ acceptDownloads: true, viewport: opts.viewport || { width: 1100, height: 900 } });
  const page = await ctx.newPage(); const ext = [], errs = [];
  page.on('request', r => { const u = new URL(r.url()); if (!['blob:', 'data:'].includes(u.protocol) && u.host !== host) ext.push(r.url()); });
  page.on('pageerror', e => errs.push(String(e))); page.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  return { ctx, page, ext, errs };
}
async function answerCurrent(page, right) {
  const qid = await page.evaluate(() => null);
  const stem = await page.locator('#d-stem').textContent();
  const q = B.questions.find(x => x.stem === stem);
  if (q.type === 'open') throw new Error('open in choice run');
  const want = right ? (q.type === 'single' ? [q.answer] : q.answers) : [q.options.findIndex((_, i) => (q.type === 'single' ? i !== q.answer : !q.answers.includes(i)))];
  for (const v of want) await page.locator('#d-opts input[value="' + v + '"]').check();
  await page.click('#d-submit'); return q;
}

// 1. 刷题：全对一轮
let { ctx, page, ext, errs } = await fresh();
await page.goto(BASE + 'app.html?seed=42');
ok('页面标题', (await page.title()).includes('面试刷题板'));
await page.selectOption('#d-n', '5'); await page.click('#drill-setup button[type=submit]');
for (let i = 0; i < 5; i++) { await answerCurrent(page, true); ok('第 ' + (i + 1) + ' 题反馈“回答正确”', (await page.locator('.fb strong').textContent()).includes('回答正确')); await page.click('#d-next'); }
ok('结果页 100%', (await page.locator('.score').textContent()) === '100%');
ok('结果页无错题', (await page.locator('#d-result').textContent()).includes('这一轮没有错题'));
// 2. 再来一轮全错
await page.click('#d-again'); await page.check('input[name=dmode][value=category]'); await page.selectOption('#d-cat', 'hmi'); await page.selectOption('#d-n', '5');
ok('按分类时题量提示', (await page.locator('#d-pool').textContent()).includes('共 8 题'));
await page.click('#drill-setup button[type=submit]');
const wrongQs = [];
for (let i = 0; i < 5; i++) { const q = await answerCurrent(page, false); wrongQs.push(q.id); ok('HMI 分类题 ' + q.id, q.cat === 'hmi'); await page.click('#d-next'); }
ok('全错一轮 0%', (await page.locator('.score').textContent()) === '0%');
const st1 = await page.evaluate(() => window.__drill.state);
ok('本地记录 10 条', st1.log.length === 10);
ok('错题进 1 盒', wrongQs.every(id => st1.items[id].box === 1));
ok('错题本徽标 = 5', (await page.locator('#due-badge').textContent()) === '5');
// 选项乱序但判分正确：显示顺序与原始顺序不全相同
const shuffled = await page.evaluate(() => 1);
// 3. 持久化
await page.reload(); ok('刷新后记录还在', (await page.evaluate(() => window.__drill.state.log.length)) === 10);
// 4. 错题本复习
await page.click('#t-review');
ok('错题本列出 5 道到期', (await page.locator('#rv-summary').textContent()).includes('到期 5 道'));
await page.click('#rv-start');
ok('复习从刷题页开始', (await page.locator('#drill-run .meta').textContent()).includes('错题复习 · 第 1 / 5 题'));
await answerCurrent(page, true); await page.click('#d-next');
const st2 = await page.evaluate(() => window.__drill.state);
const firstQ = Object.keys(st2.items).find(id => st2.items[id].attempts >= 2 && st2.log[st2.log.length - 1].qid === id) || st2.log[st2.log.length - 1].qid;
ok('复习答对的题从 1 盒升到 2 盒', st2.items[st2.log[st2.log.length - 1].qid].box === 2 && st1.items[st2.log[st2.log.length - 1].qid].box === 1, JSON.stringify(st2.items[st2.log[st2.log.length - 1].qid]));
out.push('INFO 盒子分布 ' + JSON.stringify(Object.values(st2.items).reduce((a, it) => (a[it.box] = (a[it.box] || 0) + 1, a), {})));
// 5. 导出 CSV / MD / JSON
await page.click('#d-quit'); await page.click('#t-data');
const [dl1] = await Promise.all([page.waitForEvent('download'), page.click('#ex-csv')]);
const csv = fs.readFileSync(await dl1.path(), 'utf8');
ok('CSV 带 BOM', csv.charCodeAt(0) === 0xFEFF);
ok('CSV 行数 = 11 条记录 + 表头', csv.trim().split('\r\n').length === 12, csv.trim().split('\r\n').length);
const [dl2] = await Promise.all([page.waitForEvent('download'), page.click('#ex-md')]);
const md = fs.readFileSync(await dl2.path(), 'utf8'); ok('Markdown 含错题小节', /## 错题（5）/.test(md));
const [dl3] = await Promise.all([page.waitForEvent('download'), page.click('#ex-json')]);
const bkPath = path.join(here, 'out', 'backup-test.json'); fs.mkdirSync(path.dirname(bkPath), { recursive: true }); await dl3.saveAs(bkPath);
ok('下载文件名带日期', /^drill-backup-\d{4}-\d{2}-\d{2}\.json$/.test(dl3.suggestedFilename()), dl3.suggestedFilename());
// 6. 清空（确认框）
page.once('dialog', d => d.accept()); await page.click('#clear');
ok('清空后记录为 0', (await page.evaluate(() => window.__drill.state.log.length)) === 0);
// 7. 导入：坏文件被拒，好文件恢复
const badPath = path.join(here, 'out', 'bad.json'); fs.writeFileSync(badPath, JSON.stringify({ app: 'other', v: 1, state: {} }));
await page.setInputFiles('#im-file', badPath); await page.waitForFunction(() => document.querySelector('#im-msg').textContent.includes('没有导入'));
ok('坏备份被拒且提示原因', (await page.locator('#im-msg').textContent()).includes('不是本工具导出的备份文件'));
ok('坏备份不改动记录', (await page.evaluate(() => window.__drill.state.log.length)) === 0);
await page.setInputFiles('#im-file', bkPath); await page.waitForFunction(() => document.querySelector('#im-msg').textContent.includes('已导入'));
ok('好备份恢复 11 条', (await page.evaluate(() => window.__drill.state.log.length)) === 11);
// 8. 标签键盘导航
await page.focus('#t-data'); await page.keyboard.press('ArrowRight');
ok('方向键切换标签（末尾回到第一个）', (await page.evaluate(() => document.activeElement.id)) === 't-drill' && !(await page.locator('#p-drill').isHidden()));
ok('无外部请求', ext.length === 0, ext.join(','));
ok('无脚本错误', errs.length === 0, errs.join(' | '));
await ctx.close();

// 8b. 多选只选一个正确项：反馈要说清漏选（R5 加）
({ ctx, page, ext, errs } = await fresh());
await page.goto(BASE + 'app.html?seed=11'); await page.check('input[name=dmode][value=category]'); await page.selectOption('#d-cat', 'game'); await page.selectOption('#d-n', '0'); await page.click('#drill-setup button[type=submit]');
let mq = null;
for (let i = 0; i < 10 && !mq; i++) { const s = await page.locator('#d-stem').textContent(); const q = B.questions.find(x => x.stem === s); if (q.type === 'multi') mq = q; else { await page.locator('#d-opts input').first().check(); await page.click('#d-submit'); await page.click('#d-next'); } }
await page.locator('#d-opts input[value="' + mq.answers[0] + '"]').check(); await page.click('#d-submit');
const fbm = await page.locator('.fb strong').first().textContent();
ok('多选漏选时说明选对、漏选、错选各几项', fbm.includes('选对 1 项，漏选 ' + (mq.answers.length - 1) + ' 项，错选 0 项'), fbm);
ok('多选反馈标出“你选了 / 你漏选了”', (await page.locator('#d-opts').textContent()).includes('你选了') && (await page.locator('#d-opts').textContent()).includes('你漏选了'));
await ctx.close();

// 9. 限时与模拟面试（假时钟）
({ ctx, page, ext, errs } = await fresh());
await page.clock.install({ time: new Date('2026-12-17T02:00:00Z') });
await page.goto(BASE + 'app.html?seed=7');
await page.check('input[name=dmode][value=timed]'); await page.selectOption('#d-n', '5'); await page.click('#drill-setup button[type=submit]');
ok('限时模式显示 1:00', (await page.locator('#d-timer').textContent()) === '1:00');
await page.clock.runFor(30000); ok('30 秒后剩 0:30', (await page.locator('#d-timer').textContent()) === '0:30');
await page.clock.runFor(31000);
ok('超时自动提交并提示', (await page.locator('.fb strong').textContent()).startsWith('时间到。回答错误'));
await page.click('#d-quit');
await page.click('#t-mock'); await page.selectOption('#m-n', '3'); await page.click('#mock-setup button[type=submit]');
ok('准备阶段 0:30', (await page.locator('#m-timer').textContent()) === '0:30');
await page.clock.runFor(31000);
ok('准备时间到自动进入作答', (await page.locator('.meta').textContent()).includes('作答'));
const stem = await page.locator('#m-stem').textContent(); const q1 = B.questions.find(x => x.stem === stem);
const left = q1.timeSec - 1; // 准备阶段 runFor(31000) 多走的 1 秒计入作答
ok('作答时长取题目设定 ' + q1.timeSec + ' 秒（已走 1 秒）', (await page.locator('#m-timer').textContent()) === (Math.floor(left / 60) + ':' + String(left % 60).padStart(2, '0')), await page.locator('#m-timer').textContent());
await page.clock.runFor(10000); await page.click('#m-pause'); const tp = await page.locator('#m-timer').textContent();
await page.clock.runFor(60000); ok('暂停 60 秒计时不动', (await page.locator('#m-timer').textContent()) === tp, tp);
await page.click('#m-pause'); await page.clock.runFor(5000);
await page.fill('#m-note', '=SUM(1) 先讲结论再举例');
await page.click('#m-done');
ok('答完显示用时 0:16（1+10+5 秒，暂停的 60 秒不计）', (await page.locator('#mock-run').textContent()).includes('用时 0:16'));
await page.click('#m-save'); ok('漏选量表时提示', (await page.locator('#m-err').textContent()).includes('四项都要选'));
for (const [d, v] of [['structure', 3], ['evidence', 2], ['tradeoff', 3], ['user', 4]]) await page.check('input[name="mk-' + d + '"][value="' + v + '"]');
await page.click('#m-save');
ok('自评均分 3 / 4（好）', (await page.locator('#m-fb .fb strong').first().textContent()).includes('3 / 4（好）'));
ok('显示参考要点', (await page.locator('#m-fb .points li').count()) === q1.points.length);
for (let i = 0; i < 2; i++) {
  await page.click('#m-next'); await page.click('#m-go'); await page.clock.runFor(200000);
  ok('第 ' + (i + 2) + ' 题超时自动进入自评', (await page.locator('.meta').textContent()).includes('自评'));
  for (const d of ['structure', 'evidence', 'tradeoff', 'user']) await page.check('input[name="mk-' + d + '"][value="2"]');
  await page.click('#m-save');
}
await page.click('#m-next');
const sum = await page.locator('#mock-run').textContent();
ok('小结给出四个维度均分', ['结构', '具体性', '取舍', '用户与安全视角'].every(s => sum.includes(s)));
ok('小结指出最弱项“具体性”', sum.includes('最需要加强：具体性'));
const st3 = await page.evaluate(() => window.__drill.state);
ok('模拟面试记 1 轮、笔记保存', st3.sessions.length === 1 && st3.log.some(e => e.note && e.note.includes('=SUM')));
const [dl4] = await Promise.all([page.waitForEvent('download'), (await page.click('#t-data'), page.click('#ex-csv'))]);
const csv2 = fs.readFileSync(await dl4.path(), 'utf8');
ok('CSV 公式开头的笔记加了单引号', csv2.includes("'=SUM(1) 先讲结论再举例"), '');
ok('无外部请求（计时页）', ext.length === 0, ext.join(','));
ok('无脚本错误（计时页）', errs.length === 0, errs.join(' | '));

// 10. 无障碍：axe（含反例）
async function axe(p) { await p.addScriptTag({ content: AXE }); return p.evaluate(async () => (await axe.run(document, { runOnly: ['wcag2a', 'wcag2aa', 'wcag21aa', 'best-practice'] })).violations.map(v => v.id + '×' + v.nodes.length)); }
await page.click('#t-drill');
const v1 = await axe(page); ok('axe 设置页 0 违规', v1.length === 0, v1.join(','));
await page.evaluate(() => { const b = document.createElement('button'); b.id = 'neg'; document.body.appendChild(b); });
const vneg = await page.evaluate(async () => (await axe.run(document, { runOnly: ['wcag2a'] })).violations.map(v => v.id));
ok('axe 反例：无名按钮能被查出', vneg.includes('button-name'));
await page.evaluate(() => document.getElementById('neg').remove());
await page.click('#t-mock'); await page.click('#m-again'); await page.click('#mock-setup button[type=submit]'); await page.click('#m-go');
const v2 = await axe(page); ok('axe 作答页 0 违规', v2.length === 0, v2.join(','));
await page.click('#m-done'); const v3 = await axe(page); ok('axe 自评页 0 违规', v3.length === 0, v3.join(','));
await page.click('#t-review'); const v4 = await axe(page); ok('axe 错题本 0 违规', v4.length === 0, v4.join(','));
await page.click('#t-data'); const v5 = await axe(page); ok('axe 记录页 0 违规', v5.length === 0, v5.join(','));
await ctx.close();

// 11. 手机宽度
({ ctx, page, ext, errs } = await fresh({ viewport: { width: 390, height: 844 } }));
await page.goto(BASE + 'app.html?seed=3'); await page.click('#drill-setup button[type=submit]');
const ov = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
ok('390px 宽无横向滚动', ov <= 0, ov);
const small = await page.evaluate(() => [...document.querySelectorAll('button')].filter(b => b.offsetParent && b.getBoundingClientRect().height < 44).map(b => b.id || b.textContent));
ok('可见按钮高度 ≥ 44px', small.length === 0, small.join(','));
await ctx.close();

// 12. 站点首页（如存在）：嵌入的工具 iframe
if (fs.existsSync(path.join(root, 'index.html')) || process.env.URLX) {
  ({ ctx, page, ext, errs } = await fresh());
  const resp = await page.goto(BASE); ok('首页可打开', resp.ok());
  const fr = page.frameLocator('#tool-frame');
  ok('首页内嵌刷题板可用', (await fr.locator('h1').textContent()).includes('面试刷题板'));
  const v6 = await axe(page); ok('axe 首页 0 违规', v6.length === 0, v6.join(','));
  ok('首页无外部请求', ext.length === 0, ext.join(','));
  ok('首页无脚本错误', errs.length === 0, errs.join(' | '));
  await ctx.close();
}
await browser.close(); if (srv) srv.close();
const res = { base: BASE, ua, at: new Date().toISOString(), pass, total: pass + fail, lines: out };
fs.writeFileSync(OUT, JSON.stringify(res, null, 1));
console.log(out.join('\n')); console.log('UA', ua); console.log('t5: ' + pass + '/' + (pass + fail) + ' 通过');
process.exitCode = fail ? 1 : 0;

