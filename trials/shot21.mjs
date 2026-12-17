// shot21：新版站点截图 + 文案 + 交互检查。URLX 指向线上时，SHOTS 指定截图目录，结果写 shot21_live_result.json
import { chromium } from 'playwright-core'; import fs from 'node:fs'; import path from 'node:path';
import { serve } from './serve.mjs';
const HERE = path.dirname(new URL(import.meta.url).pathname); const ROOT = path.resolve(HERE, '..');
let server = null; let BASE = process.env.URLX; if (!BASE) { server = await serve(ROOT, 8934); BASE = 'http://127.0.0.1:8934/'; }
const OUT = process.env.SHOTS ? path.resolve(process.env.SHOTS) : path.join(ROOT, 'screenshots'); fs.mkdirSync(OUT, { recursive: true });
const RES = path.join(HERE, process.env.URLX ? 'shot21_live_result.json' : 'shot21_result.json');
const lines = []; let pass = 0, fail = 0;
const ok = (name, c, info = '') => { c ? pass++ : fail++; lines.push((c ? 'PASS ' : 'FAIL ') + name + (c ? '' : '  ' + (typeof info === 'string' ? info : JSON.stringify(info)))); };
const b = await chromium.launch({ headless: true }); const p = await b.newPage({ viewport: { width: 1440, height: 1000 } });
await p.goto(BASE + 'index.html'); await p.waitForTimeout(900);
await p.screenshot({ path: path.join(OUT, '01-hero.png') });
await p.evaluate(() => document.querySelectorAll('.reveal').forEach(e => e.classList.add('in-view')));
await p.waitForTimeout(500);
const shot = async (sel, name) => { const el = p.locator(sel).first(); await el.scrollIntoViewIfNeeded(); await p.waitForTimeout(250); await el.screenshot({ path: path.join(OUT, name) }); };
const fr = p.frameLocator('#tool-frame');
await p.locator('#tool-frame').scrollIntoViewIfNeeded(); await p.waitForTimeout(700);
await fr.locator('#d-n').selectOption('5'); await fr.locator('#drill-setup button[type=submit]').click();
await fr.locator('#d-opts input').first().check(); await fr.locator('#d-submit').click(); await p.waitForTimeout(300);
await shot('#tool-frame', '02-tool-feedback.png');
await shot('#modes', '03-modes.png'); await shot('#brief', '04-brief.png');
await shot('#github .chart', '05-github-chart.png'); await shot('#repo-list', '06-repos.png');
await shot('#design .design-index-wrap', '07-design.png'); await shot('#proof', '08-proof.png');
const a = await b.newPage({ viewport: { width: 1100, height: 900 } }); await a.goto(BASE + 'app.html?seed=5');
await a.click('#t-mock'); await a.selectOption('#m-n', '3'); await a.click('#mock-setup button[type=submit]'); await a.click('#m-go'); await a.waitForTimeout(1200);
await a.screenshot({ path: path.join(OUT, '09-mock-answer.png') });
await a.click('#m-done'); for (const [d, v] of [['structure', 3], ['evidence', 2], ['tradeoff', 3], ['user', 3]]) await a.check('input[name="mk-' + d + '"][value="' + v + '"]');
await a.click('#m-save'); await a.waitForTimeout(200); await a.screenshot({ path: path.join(OUT, '10-mock-rubric.png'), fullPage: true });
const m = await b.newPage({ viewport: { width: 390, height: 844 } }); await m.goto(BASE + 'index.html'); await m.waitForTimeout(700);
await m.screenshot({ path: path.join(OUT, '11-mobile-hero.png') });
const ov = await m.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
ok('390px 宽首页无横向滚动', ov <= 0, ov);
const m2 = await b.newPage({ viewport: { width: 390, height: 844 } }); await m2.goto(BASE + 'app.html?seed=2'); await m2.click('#drill-setup button[type=submit]'); await m2.screenshot({ path: path.join(OUT, '12-mobile-app.png') });

// 文案检查：去掉 5 轮迭代原文（里面引用了待扫描词）与嵌入刷题板
const html = await p.content();
const text = await p.evaluate(() => { const c = document.querySelector('main').cloneNode(true); const r = c.querySelector('#rounds'); if (r) r.remove(); const f = c.querySelector('iframe'); if (f) f.remove(); return c.innerText; });
const appText = await a.evaluate(() => document.body.innerText);
const CL = '赋能 闭环 抓手 颠覆 极致 一站式 全方位 无缝 助力 打造 引领 重新定义 不仅仅是 不只是 而是 而不是 正好 恰好 本身也是 不靠 值得一提 总而言之 众所周知 毋庸置疑'.split(' ');
const hits = CL.filter(w => text.includes(w) || appText.includes(w));
ok('套话词扫描（页面去掉 5 轮迭代 + 刷题板）0 命中', hits.length === 0, hits);
ok('建议值标注 ≥5 处', (text.match(/建议值/g) || []).length >= 5, (text.match(/建议值/g) || []).length);
ok('推断标注 ≥8 处', (text.match(/推断/g) || []).length >= 8, (text.match(/推断/g) || []).length);
ok('受限项写明（Anki 导入、上架）', text.includes('Anki 桌面版导入') && text.includes('上架') && (text.match(/受限/g) || []).length >= 3, (text.match(/受限/g) || []).length);
ok('写明不联网、不收集数据、不承诺面试结果', text.includes('不联网') && text.includes('不收集') && text.includes('不承诺面试结果'));
ok('和 05 / 10 / 20 / 03 / 18 / 16 方向的关系表', ['05 汽车 HMI 知识库', '10 游戏 / HMI 设计岗位日更表', '20 JD 摘录板', '03 作品集叙事审阅', '18 多模态语音测试用例', '16 座舱拆解周报'].every(w => text.includes(w)));
ok('证据口径：第三方榜单、累计已售、不是月销', text.includes('第三方榜单') && text.includes('累计已售') && text.includes('不是月销'));
ok('三条已知证据都在（19.99 / 29.9 / 199）', ['19.99', '29.9', '199 元'].every(w => text.includes(w)));
ok('无 AI 生成插图，并写明图形来自真实数据', !html.includes('<figure class="ai"') && text.includes('没有 AI 生成插图') && await p.evaluate(() => document.querySelectorAll('main img').length === 0));
ok('保留 50 个设计仓库 + 12 份全球规范', await p.evaluate(() => document.querySelectorAll('#design-grid .design-tile').length === 50) && text.includes('全球坐标') && text.includes('WCAG 2.2') && text.includes('ISO 15008'));
ok('页面上 5 轮迭代', await p.evaluate(() => document.querySelectorAll('#rounds li').length === 5));
ok('刷题板脚注写明不代表面试结果', appText.includes('不代表任何公司的面试标准或结果'));
ok('引用题在刷题板里显示出处链接', await (async () => { const q = await b.newPage(); await q.goto(BASE + 'app.html?seed=1'); await q.check('input[name=dmode][value=category]'); await q.selectOption('#d-cat', 'hmi'); await q.selectOption('#d-n', '0'); await q.click('#drill-setup button[type=submit]'); let found = false; for (let i = 0; i < 8 && !found; i++) { await q.locator('#d-opts input').first().check(); await q.click('#d-submit'); found = (await q.locator('.src a').count()) > 0; if (!found) await q.click('#d-next'); } return found; })());

// 交互：模式切换 / 仓库筛选 / 设计仓库筛选 / 证据标签
await p.locator('#mode-tab-mock').click();
ok('模式标签可切换', await p.locator('#mode-panel-mock').isVisible() && !(await p.locator('#mode-panel-drill').isVisible()));
await p.locator('[data-repo-filter="实测通过"]').click();
const repoShown = await p.locator('#repo-list .repo-row:visible').count();
ok('仓库筛选：实测通过 = 5', repoShown === 5, repoShown);
await p.locator('[data-design-filter="动效"]').click();
const dShown = await p.locator('#design-grid .design-tile:visible').count();
ok('设计仓库筛选：动效 = 6', dShown === 6, dShown);
await p.locator('#ptab-risks').click();
ok('证据标签可切换（20 项风险）', await p.locator('#risks').isVisible() && (await p.locator('#risks .risk-item').count()) === 20);
await p.locator('#ptab-rounds').click();
ok('5 轮迭代标签可切换', await p.locator('#rounds').isVisible() && (await p.locator('#rounds li').count()) === 5);

await b.close(); if (server) server.close();
fs.writeFileSync(RES, JSON.stringify({ at: new Date().toISOString(), base: BASE, pass, total: pass + fail, lines }, null, 1));
console.log(lines.filter(l => !l.startsWith('PASS')).join('\n')); console.log('shot21: ' + pass + '/' + (pass + fail));
process.exitCode = fail ? 1 : 0;
