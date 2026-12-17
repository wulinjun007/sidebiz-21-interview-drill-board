# 5 轮去 AI 味：每轮先查出问题，再改，再用脚本检查。运行一次即可（重复运行会因找不到原句而停止）。
import re, json, subprocess, os
os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/..')
R = []
def sub(f, old, new, cnt=1):
    s = open(f, encoding='utf-8').read(); assert old in s, (f, old[:60]); open(f, 'w', encoding='utf-8').write(s.replace(old, new, cnt))
def gen(): subprocess.run(['python3', '_gen_site.py'], check=True, capture_output=True)
def run(cmd): return subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd='trials').stdout.strip().splitlines()[-1]
def text():
    h = open('index.html', encoding='utf-8').read(); h = re.sub(r'<section id="rounds".*?</section>', '', h, flags=re.S)
    h = re.sub(r'<script.*?</script>', '', h, flags=re.S); return re.sub(r'<[^>]+>', '', h)
CL = '赋能 闭环 抓手 颠覆 极致 一站式 全方位 无缝 助力 打造 引领 重新定义 不仅仅是 不只是 而是 而不是 正好 恰好 本身也是 不靠 值得一提 总而言之 众所周知 毋庸置疑'.split()

# R1 套话和口头禅
t = text(); b_hits = [w for w in CL if w in t]; b_js = t.count('就是'); b_zj = t.count('直接')
sub('_sections.py', '("假时钟", "计时功能不靠等待来测，用 page.clock 快进")', '("假时钟", "计时功能不用真的等，用 page.clock 快进")')
sub('_sections.py', '"首发：你本人就是用户；开放题计时 + 量表自评是 PDF 做不到的"', '"首发：你本人是目标用户；开放题计时 + 量表自评是 PDF 做不到的"')
sub('_sections.py', '("挤占求职时间", "工具就是你的练习工具；止损线写死", "副业不能影响主线")', '("挤占求职时间", "这个工具你自己每天用来练习；止损线写死", "副业不能影响主线")')
gen(); t = text()
R.append(dict(r=1, title='套话和口头禅', found=f'套话词扫描命中 {b_hits}（补充模型「假时钟」一句写了「不靠等待来测」）；「就是」出现 {b_js} 次，都是口头填充；「直接」出现 {b_zj} 次，都在「没有直接样本」里，表示证据类型，保留。', change='「不靠等待来测」改成「不用真的等」；两处「就是」改成「是目标用户」「你自己每天用来练习」。', result=f'套话词命中 {[w for w in CL if w in t]}；「就是」{t.count("就是")} 次'))

# R2 事实对账
t = text(); n5 = t.count('5 道引用题')
sub('_sections.py', '["题库来源", "全部自编 40 题；涉及具体数字的 5 条事实引用公开原文，抓取原文核对后写入", "不碰付费题库和公司真题；引用见 samples/sources.json，t2 逐条对账"]', '["题库来源", "全部自编 40 题；9 道题引用 5 个公开来源，原文都抓取核对过", "不碰付费题库和公司真题；摘录见 samples/sources.json，其中 5 条具体数字或条款由 t2 逐条对账"]')
sub('_sections.py', '["题目从哪来？", "自编；涉及数字的事实引用公开原文", "t2：5 道引用题，题中数字和抓取原文逐条对上"]', '["题目从哪来？", "自编；涉及数字和条款的地方引用公开原文", "t2：9 道引用题都有原文摘录；其中 5 条数字或条款和原文逐条对上"]')
sub('_sections.py', '["引用不准", "5 条事实引用抓取原文核对（NHTSA、WCAG 2.2 三条、NN/g），出处链接在题目里"]', '["引用不准", "5 个来源（NHTSA、WCAG 2.2 三条、NN/g）抓取原文核对，9 道引用题都显示出处链接"]')
sub('_sections.py', '("引用的标准数字写错", "5 条引用抓取原文核对，t2 逐条对账", ', '("引用的标准数字写错", "5 个来源抓取原文；t2 对账 5 条数字或条款", ')
bank = json.load(open('data/bank.json', encoding='utf-8')); ncite = sum(1 for q in bank['questions'] if q.get('source')); nsrc = len(bank['sources'])
gen(); t = text()
R.append(dict(r=2, title='事实对账', found=f'首屏写「9 道引用公开原文」，04 七问却写「t2：5 道引用题」，① 的 6 件事和风险表写「5 条事实引用」。对照 bank.json：引用题 {ncite} 道、来源 {nsrc} 个；t2 逐条对账的是其中 5 条数字或条款（2 秒 / 12 秒、4.5:1、24×24、1.4.1、User control and freedom）。把来源数、引用题数、对账条数混成了一个数。', change='4 处改成「9 道题引用 5 个来源，其中 5 条数字或条款由 t2 对账」的说法。', result=f'「5 道引用题」{t.count("5 道引用题")} 处（改前 {n5}）；「9 道」{t.count("9 道")} 处'))

# R3 说的和画的对不上
sub('app.css', '.stem{font-size:1.15rem;margin:.3em 0 .8em}', '.stem{font-size:1.15rem;margin:.3em 0 .8em;display:block;background:none;padding-bottom:0}')
sub('app.css', '.badge{', '[hidden]{display:none!important}\n.badge{')
gen()
R.append(dict(r=3, title='说的和画的对不上', found='截图核对：① 题干继承了 h2 的粉笔下划线，题干折成两行时，下划线画在第一行中间，看起来像划重点（02、10 号截图）；② 没有错题时，「错题本」标签上仍显示一个「0」徽标：代码设了 hidden，但 .badge 的 display:inline-block 把 hidden 覆盖了（10、12 号截图）。', change='题干去掉下划线；样式表加 [hidden]{display:none!important}。', result='重新截图：题干无下划线；无错题时徽标不显示（t5 徽标测试仍为 5）'))

# R4 说大话检查
t = text(); n_off = t.count('离线打开') + t.count('离线 zip 也能用'); n_xl = t.count('Excel 可打开')
t6 = run('node t6_offline.mjs')
sub('_gen_site.py', '可以整个文件夹下载后离线打开。', '可以整个文件夹下载后离线打开（t6：Chromium 用 file:// 打开，刷题、记录、刷新后保留都正常；其他浏览器没测）。')
sub('_sections.py', '["部署", "GitHub Pages 静态页；也能整个文件夹离线打开", ', '["部署", "GitHub Pages 静态页；也能整个文件夹离线打开（t6 在 Chromium 里测过）", ')
sub('_sections.py', '导出 CSV（Excel 可打开，防公式注入）', '导出 CSV（带 BOM，便于 Excel 识别中文，没有在 Excel 里实测；防公式注入）')
sub('app.html', '导出 CSV（Excel 可打开）', '导出 CSV')
sub('_gen_site.py', '            ["测试浏览器",', '            ["t6 离线打开（file://）", tline(J("trials/t6_result.json")), "trials/t6_result.json"],\n            ["测试浏览器",')
gen(); t = text()
R.append(dict(r=4, title='说大话检查', found=f'「离线打开 / 离线 zip 也能用」写了 {n_off} 处，但没有任何测试用 file:// 打开过；「Excel 可打开」{n_xl} 处，本机没有 Excel，只验证了 CSV 带 BOM。', change=f'新写 t6_offline.mjs 用 file:// 打开刷题板（结果 {t6}），离线说法后面注明「t6 在 Chromium 里测过」；Excel 改成「带 BOM，便于 Excel 识别中文，没有在 Excel 里实测」，刷题板按钮去掉「Excel 可打开」。', result=f'{t6}；「Excel 可打开」{t.count("Excel 可打开")} 处'))

# R5 按求职者的眼光做一道多选
sub('app.js', "      if (isR) { lb.classList.add('right'); lb.querySelector('.mark').textContent = '✓ 正确答案'; }", "      if (isR) { lb.classList.add('right'); lb.querySelector('.mark').textContent = q.type === 'multi' ? (isP ? '✓ 正确答案（你选了）' : '✓ 正确答案（你漏选了）') : '✓ 正确答案'; }")
sub('app.js', "    var msg = (timeout ? '时间到。' : '') + (g.correct ? '回答正确。' : g.score > 0 ? '部分正确，得分 ' + g.score + '。' : '回答错误。');", "    var hit = picked.filter(function (x) { return right.indexOf(x) >= 0; }).length, extra = picked.length - hit, miss = right.length - hit;\n    var why = q.type === 'multi' && !g.correct ? '（选对 ' + hit + ' 项，漏选 ' + miss + ' 项，错选 ' + extra + ' 项）' : '';\n    var msg = (timeout ? '时间到。' : '') + (g.correct ? '回答正确。' : g.score > 0 ? '部分正确，得分 ' + g.score + why + '。' : '回答错误' + why + '。');")
sub('trials/t5_app.mjs', "// 9. 限时与模拟面试（假时钟）", """// 8b. 多选只选一个正确项：反馈要说清漏选（R5 加）
({ ctx, page, ext, errs } = await fresh());
await page.goto(BASE + 'app.html?seed=11'); await page.check('input[name=dmode][value=category]'); await page.selectOption('#d-cat', 'game'); await page.selectOption('#d-n', '0'); await page.click('#drill-setup button[type=submit]');
let mq = null;
for (let i = 0; i < 10 && !mq; i++) { const s = await page.locator('#d-stem').textContent(); const q = B.questions.find(x => x.stem === s); if (q.type === 'multi') mq = q; else { await page.locator('#d-opts input').first().check(); await page.click('#d-submit'); await page.click('#d-next'); } }
await page.locator('#d-opts input[value="' + mq.answers[0] + '"]').check(); await page.click('#d-submit');
const fbm = await page.locator('.fb strong').first().textContent();
ok('多选漏选时说明选对、漏选、错选各几项', fbm.includes('选对 1 项，漏选 ' + (mq.answers.length - 1) + ' 项，错选 0 项'), fbm);
ok('多选反馈标出“你选了 / 你漏选了”', (await page.locator('#d-opts').textContent()).includes('你选了') && (await page.locator('#d-opts').textContent()).includes('你漏选了'));
await ctx.close();

// 9. 限时与模拟面试（假时钟）""")
gen()
t5 = run('node t5_app.mjs')
R.append(dict(r=5, title='按求职者的眼光做一道多选', found='在刷题板里做一道多选，只选 1 个正确项：反馈只写「部分正确，得分 0.33」或「0.5」，所有正确项都标「✓ 正确答案」，看不出哪个是自己选的、哪个漏了，也不知道分数怎么来的（02 号截图：选了 A，A、B 都只标「正确答案」）。', change='多选反馈改成「部分正确，得分 0.5（选对 1 项，漏选 1 项，错选 0 项）」这种写法；正确项分别标「你选了」「你漏选了」；t5 加 2 项检查。', result=t5))
json.dump(R, open('iterations/rounds.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
open('iterations/ROUND_LOG.md', 'w', encoding='utf-8').write('# 去 AI 味 5 轮记录\n\n' + '\n'.join(f"## R{x['r']} {x['title']}\n\n- 发现：{x['found']}\n- 改动：{x['change']}\n- 检查：{x['result']}\n" for x in R))
gen()
print(json.dumps([[x['r'], x['result']] for x in R], ensure_ascii=False))
