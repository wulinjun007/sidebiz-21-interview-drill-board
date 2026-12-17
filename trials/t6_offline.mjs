// t6_offline.mjs — 用 file:// 打开 app.html（模拟下载 zip 后离线使用）：能刷题、能记录、刷新后保留、没有网络请求
import { chromium } from 'playwright-core'; import path from 'node:path'; import fs from 'node:fs';
const HERE = path.dirname(new URL(import.meta.url).pathname); const ROOT = path.resolve(HERE, '..');
const lines = []; let pass = 0, fail = 0; const ok = (n, c, i = '') => { c ? pass++ : fail++; lines.push((c ? 'PASS ' : 'FAIL ') + n + (c ? '' : '  ' + i)); };
const b = await chromium.launch({ headless: true }); const ctx = await b.newContext(); const p = await ctx.newPage();
const net = []; p.on('request', r => { if (!r.url().startsWith('file:')) net.push(r.url()); });
const errs = []; p.on('pageerror', e => errs.push(String(e)));
await p.goto('file://' + path.join(ROOT, 'app.html') + '?seed=3');
ok('file:// 打开后题库加载', (await p.locator('#d-pool').textContent()).includes('共 27 题'), await p.locator('#d-pool').textContent());
await p.selectOption('#d-n', '5'); await p.click('#drill-setup button[type=submit]');
await p.locator('#d-opts input').first().check(); await p.click('#d-submit');
ok('提交后有反馈', (await p.locator('.fb').count()) === 1);
await p.reload();
ok('刷新后记录保留', (await p.evaluate(() => window.__drill.state.log.length)) === 1);
ok('没有网络请求', net.length === 0, net.join(','));
ok('没有脚本错误', errs.length === 0, errs.join('|'));
await b.close();
fs.writeFileSync(path.join(HERE, 't6_result.json'), JSON.stringify({ at: new Date().toISOString(), pass, total: pass + fail, lines }, null, 1));
console.log(lines.join('\n')); console.log('t6: ' + pass + '/' + (pass + fail));
