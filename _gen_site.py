# -*- coding: utf-8 -*-
# 方向 21 站点生成：index.html、report.md、项目卡 SVG、图表、排序 JSON。运行：python3 _gen_site.py
import json, html, sys, re, base64
from pathlib import Path
from datetime import datetime, timedelta, timezone
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from _content import R as RAW_REPOS, EXCLUDED
from _sections import S, RISKS, MODELS, EXTRA
E = html.escape
BOARD, BOARD2, CHALK, DIM, YEL, BLUE, PINK = "#1f3a32", "#24433a", "#f4f1e8", "#cfcabb", "#f7d86b", "#9fd3ec", "#f4a7a0"
HAND = "Kaiti SC,STKaiti,KaiTi,AR PL UKai CN,serif"
SANS = "PingFang SC,Noto Sans CJK SC,Microsoft YaHei,sans-serif"
LIVE = "https://wulinjun007.github.io/sidebiz-21-interview-drill-board/"
REPO = "https://github.com/wulinjun007/sidebiz-21-interview-drill-board"
def J(p):
    f = ROOT / p
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
SH = timezone(timedelta(hours=8))
def sh(t):
    try: return datetime.fromisoformat(t.replace("Z", "+00:00")).astimezone(SH).strftime("%Y-%m-%d %H:%M:%S")
    except Exception: return t or ""
RAWJ = J("samples/raw-info.json"); RAWI = {x["name"].lower(): x for x in RAWJ["repos"]}
T1, T2, T3, T3A, T5, SHOT = J("trials/t1_result.json"), J("trials/t2_result.json"), J("trials/t3_result.json"), J("trials/t3_genanki_result.json"), J("trials/t5_result.json"), J("trials/shot21_result.json")
T5L = J("trials/t5_live_result.json"); SHOTL = J("trials/shot21_live_result.json")
FR = J("trials/first_run_findings.json") or []
ROUNDS = J("iterations/rounds.json") or []
SRC = J("samples/sources.json")
BANK = J("data/bank.json")
repos = []
for r in RAW_REPOS:
    name, fit, collab, track, maint, status, mech, borrow, where, ev, cmd, ctrl, lic = r
    ri = RAWI[name.lower()]; info = ri["info"]; cm = ri["commit"]
    repos.append(dict(name=info.get("full") or name, sha=cm["sha"][:7], date=sh(cm["date"])[:10], stars=info["stars"], lic=lic, fit=fit, collab=collab, track=track, maint=maint,
                      score=fit + collab + track + maint, status=status, mech=mech, borrow=borrow, where=where, ev=ev, cmd=cmd, ctrl=ctrl, msg=cm.get("msg", "")))
repos.sort(key=lambda x: (-x["score"], -x["stars"]))
for i, r in enumerate(repos, 1): r["rank"] = i
TOP3 = repos[:3]
QF, QT = sh(RAWJ.get("queriedFrom", "")), sh(RAWJ.get("queriedTo", ""))
(ROOT / "samples/ranked-repos.json").write_text(json.dumps(repos, ensure_ascii=False, indent=1), encoding="utf-8")
(ROOT / "samples/verified-repos.json").write_text(json.dumps({"queried": QF + " – " + QT[11:], "tz": "Asia/Shanghai", "via": RAWJ.get("via"), "included": [{k: r[k] for k in ("rank", "name", "stars", "lic", "sha", "date", "score", "status")} for r in repos], "excluded": [{"name": a, "reason": b} for a, b in EXCLUDED]}, ensure_ascii=False, indent=1), encoding="utf-8")

def wrap(t, n):
    toks = re.findall(r'[A-Za-z0-9_.\-/+:()=×@#%]+ ?|.', t); out, cur, w = [], "", 0.0
    for tk in toks:
        tw_ = sum(0.56 if ord(c) < 128 else 1 for c in tk)
        if w + tw_ > n and cur: out.append(cur.rstrip()); cur, w = "", 0.0
        cur += tk; w += tw_
    if cur: out.append(cur.rstrip())
    return out
def tw(s): return sum(14 if ord(c) > 127 else 8 for c in s)
FILTER = '<filter id="chalk" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="4"/><feDisplacementMap in="SourceGraphic" scale="2.2"/></filter>'
NOISE = '<filter id="dust"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed="9"/><feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 0.06 0"/></filter>'
def board(W, H, label):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="{SANS}" role="img" aria-label="{E(label)}"><defs>{FILTER}{NOISE}</defs>',
            f'<rect width="{W}" height="{H}" fill="{BOARD}"/><rect width="{W}" height="{H}" filter="url(#dust)"/>']
def chalkline(x1, y1, x2, y2, col=CHALK, sw=2.4):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2 + 1.5
    return f'<path d="M{x1},{y1} Q{mx},{my} {x2},{y2}" stroke="{col}" stroke-width="{sw}" fill="none" stroke-linecap="round" filter="url(#chalk)" opacity=".9"/>'
def chalkrect(x, y, w, h, col=CHALK, sw=2.2, fill="none"):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{col}" stroke-width="{sw}" filter="url(#chalk)"/>'
def chip_col(s): return {"实测通过": (YEL, BOARD), "只读核验": (BLUE, BOARD), "反例": (PINK, BOARD)}.get(s, (CHALK, BOARD))

def repo_svg(r):
    W, H = 640, 430; o = board(W, H, f'项目卡 #{r["rank"]} {r["name"]}，总分 {r["score"]}')
    o.append(chalkrect(10, 10, W - 20, H - 20, CHALK, 2))
    o.append(f'<circle cx="{W - 62}" cy="62" r="38" fill="none" stroke="{YEL}" stroke-width="3" filter="url(#chalk)"/><text x="{W - 62}" y="70" text-anchor="middle" font-family="{HAND}" font-size="26" font-weight="700" fill="{YEL}">{r["score"]}</text><text x="{W - 62}" y="114" text-anchor="middle" font-size="11" fill="{DIM}">总分 / 100</text>')
    nm = r["name"] if len(r["name"]) <= 44 else r["name"][:43] + "…"
    fs = 19 if len(nm) <= 32 else 16
    o.append(f'<text x="30" y="44" font-size="13" fill="{DIM}">#{r["rank"]:02d} · {E(r["date"])} · commit {E(r["sha"])} · ★{r["stars"]}</text><text x="30" y="72" font-size="{fs}" font-weight="700" fill="{CHALK}">{E(nm)}</text>')
    bg, fg = chip_col(r["status"]); cw = tw(r["status"]) + 24
    o.append(f'<rect x="28" y="92" width="{cw}" height="26" rx="13" fill="{bg}"/><text x="{28 + cw / 2}" y="110" text-anchor="middle" font-size="14" font-weight="700" fill="{fg}">{E(r["status"])}</text>')
    o.append(f'<text x="{40 + cw}" y="110" font-size="13" fill="{DIM}">用在：{E(r["where"][:18])} · 许可：{E(r["lic"][:20])}</text>')
    o.append(chalkline(28, 132, W - 120, 132, BLUE, 1.6))
    y = 158
    for lab, txt in (("核心机制", r["mech"]), ("能借什么", r["borrow"]), ("注意", r["ctrl"])):
        L = wrap(txt, 34)[:2]
        if len(wrap(txt, 34)) > 2: L[1] = L[1][:-1] + "…"
        o.append(f'<text x="28" y="{y}" font-family="{HAND}" font-size="14" font-weight="700" fill="{YEL}">{lab}</text>')
        for i, ln in enumerate(L): o.append(f'<text x="102" y="{y + i * 20}" font-size="14" fill="{CHALK}">{E(ln)}</text>')
        y += 20 * len(L) + 14
    bars = [("适配", r["fit"], 40), ("协同", r["collab"], 25), ("追踪恢复", r["track"], 25), ("维护许可", r["maint"], 10)]
    for i, (lab, v, m) in enumerate(bars):
        bx = 28 + (i % 2) * 300; yy = 338 + (i // 2) * 32
        o.append(f'<text x="{bx}" y="{yy + 13}" font-size="12" fill="{DIM}">{lab}</text>{chalkrect(bx + 62, yy, 170, 16, CHALK, 1.5)}<rect x="{bx + 64}" y="{yy + 2}" width="{max(0, 166 * v / m):.0f}" height="12" fill="{YEL if i % 2 == 0 else BLUE}" opacity=".85" filter="url(#chalk)"/><text x="{bx + 240}" y="{yy + 13}" font-size="12" fill="{CHALK}">{v}/{m}</text>')
    o.append("</svg>"); return "".join(o)
(ROOT / "diagrams").mkdir(exist_ok=True)
for r in repos: (ROOT / f"diagrams/repo-{r['rank']:02d}.svg").write_text(repo_svg(r), encoding="utf-8")

def scores_svg():
    W, H = 980, 40 + 26 * len(repos) + 20; o = board(W, H, "20 个仓库总分条形图")
    for r in repos:
        y = 30 + (r["rank"] - 1) * 26; x0 = 330
        o.append(f'<text x="20" y="{y + 13}" font-size="13" fill="{CHALK}">{r["rank"]:02d} {E(r["name"][:40])}</text>')
        segs = [(r["fit"], YEL), (r["collab"], BLUE), (r["track"], CHALK), (r["maint"], PINK)]; x = x0
        for v, c in segs:
            o.append(f'<rect x="{x:.1f}" y="{y}" width="{v * 5.6:.1f}" height="16" fill="{c}" opacity=".85" filter="url(#chalk)"/>'); x += v * 5.6
        o.append(f'<text x="{x + 8:.1f}" y="{y + 13}" font-size="13" font-weight="700" fill="{YEL}">{r["score"]}</text>')
    ly = H - 12
    for i, (lab, c) in enumerate([("适配 40", YEL), ("协同 25", BLUE), ("追踪恢复 25", CHALK), ("维护许可 10", PINK)]):
        o.append(f'<rect x="{330 + i * 140}" y="{ly - 11}" width="14" height="12" fill="{c}"/><text x="{350 + i * 140}" y="{ly}" font-size="12" fill="{DIM}">{lab}</text>')
    o.append("</svg>"); return "".join(o)
(ROOT / "media").mkdir(exist_ok=True)
(ROOT / "media/scores.svg").write_text(scores_svg(), encoding="utf-8")

def flow_svg():
    W, H = 980, 360; o = board(W, H, "练习流程：刷题、模拟面试、错题本三条路线")
    o.append('<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#f4f1e8"/></marker></defs>')
    def box(x, y, w, t1, t2, col=CHALK):
        o.append(chalkrect(x, y, w, 58, col, 2.2) + f'<text x="{x + w / 2}" y="{y + 25}" text-anchor="middle" font-family="{HAND}" font-size="17" font-weight="700" fill="{col}">{E(t1)}</text><text x="{x + w / 2}" y="{y + 45}" text-anchor="middle" font-size="12" fill="{DIM}">{E(t2)}</text>')
    def arrow(x1, y1, x2, y2):
        o.append(f'<path d="M{x1},{y1} L{x2},{y2}" stroke="{CHALK}" stroke-width="2.2" fill="none" marker-end="url(#ah)" filter="url(#chalk)"/>')
    box(20, 40, 150, "刷题", "随机 / 分类 / 限时", YEL); box(220, 40, 170, "提交", "判分 + 解析 + 出处"); box(440, 40, 170, "结果页", "得分率、分类、错题")
    box(20, 150, 150, "模拟面试", "只出开放题", BLUE); box(220, 150, 170, "准备 30 秒", "到点自动开始"); box(440, 150, 170, "作答 30–120 秒", "可暂停"); box(660, 150, 140, "量表自评", "四项 × 4 档"); box(830, 150, 130, "参考要点", "小结给最弱项")
    box(20, 260, 150, "错题本", "Leitner 5 盒", PINK); box(220, 260, 170, "到期题", "0/1/3/7/14 天"); box(440, 260, 170, "复习", "答对升盒，答错回 1 盒")
    box(700, 40, 260, "本机记录", "localStorage → CSV / MD / JSON", YEL)
    for a in ((170, 69, 218, 69), (390, 69, 438, 69), (170, 179, 218, 179), (390, 179, 438, 179), (610, 179, 658, 179), (800, 179, 828, 179), (170, 289, 218, 289), (390, 289, 438, 289), (610, 69, 698, 69)): arrow(*a)
    o.append(f'<path d="M830,100 Q830,128 830,148" stroke="{DIM}" stroke-width="1.8" stroke-dasharray="6 5" fill="none" marker-end="url(#ah)"/><path d="M610,289 Q760,289 800,100" stroke="{DIM}" stroke-width="1.8" stroke-dasharray="6 5" fill="none" marker-end="url(#ah)"/>')
    o.append("</svg>"); return "".join(o)
(ROOT / "media/flow.svg").write_text(flow_svg(), encoding="utf-8")

def tests_svg(rows):
    W, H = 980, 40 + 44 * len(rows); o = board(W, H, "测试结果一览")
    for i, (name, p, t) in enumerate(rows):
        y = 24 + i * 44; frac = (p / t) if t else 0
        o.append(f'<text x="20" y="{y + 20}" font-size="15" fill="{CHALK}">{E(name)}</text>{chalkrect(330, y + 4, 520, 22, CHALK, 1.6)}<rect x="333" y="{y + 7}" width="{514 * frac:.0f}" height="16" fill="{YEL if p == t else PINK}" opacity=".85" filter="url(#chalk)"/><text x="868" y="{y + 21}" font-family="{HAND}" font-size="18" font-weight="700" fill="{YEL}">{p}/{t}</text>')
    o.append("</svg>"); return "".join(o)
trow = [("t1 核心逻辑", T1.get("pass", 0), T1.get("total", 0)), ("t2 题库与引用对账", T2.get("pass", 0), T2.get("total", 0)), ("t3 ajv + ts-fsrs", T3.get("pass", 0), T3.get("total", 0)),
        ("t3 genanki 笔记数", T3A.get("notes", 0), len(BANK.get("questions", []))), ("t5 页面工具（本地）", T5.get("pass", 0), T5.get("total", 0))]
if T5L: trow.append(("t5 页面工具（线上）", T5L.get("pass", 0), T5L.get("total", 0)))
if SHOT: trow.append(("shot21 截图与文案", SHOT.get("pass", 0), SHOT.get("total", 0)))
(ROOT / "media/tests.svg").write_text(tests_svg(trow), encoding="utf-8")

# 图片：jpg 不进仓库，压缩后以 base64 写进 js
imgs = {}
for n in ("hero", "mock", "boxes"):
    f = ROOT / f"assets/{n}-sm.jpg"
    if f.exists(): imgs[n] = "data:image/jpeg;base64," + base64.b64encode(f.read_bytes()).decode()
(ROOT / "assets/img-data.js").write_text("window.IMG = " + json.dumps(imgs) + ";\n", encoding="utf-8")

def block(b):
    k = b[0]
    if k == "h3": return f"<h3>{E(b[1])}</h3>"
    if k == "p": return f"<p>{E(b[1])}</p>"
    if k == "note": return f'<p class="note">{E(b[1])}</p>'
    if k == "ul": return "<ul>" + "".join(f"<li>{E(i)}</li>" for i in b[1]) + "</ul>"
    if k == "table":
        return '<div class="tw"><table><thead><tr>' + "".join(f'<th scope="col">{E(str(h))}</th>' for h in b[1]) + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{E(str(c))}</td>" for c in row) + "</tr>" for row in b[2]) + "</tbody></table></div>"
    return ""
def H(no, title, lead, sid):
    return f'<section id="{sid}" class="sec"><p class="no">{no}</p><h2>{E(title)}</h2><p class="lead">{E(lead)}</p>'
SEC = {s["id"]: s for s in S}
def sec(s): return H(s["no"], s["title"], s["lead"], s["id"]) + "".join(block(b) for b in s["blocks"]) + "</section>"
def fig(n, alt, cap): return f'<figure class="ai"><img data-img="{n}" alt="{E(alt)}" width="720" height="540"><figcaption>{E(cap)}（AI 生成）</figcaption></figure>'

nq = len(BANK.get("questions", [])); ncite = sum(1 for q in BANK.get("questions", []) if q.get("source"))
hero = f'''<header class="hero"><p class="kicker">副业方向 21 · 网页版刷题 / 测评 / 模拟面试</p><h1>面试刷题板</h1>
<p class="sub">给游戏交互和 HMI 设计岗用的练习工具：{nq} 道自编题，选择题即时判分，开放题计时作答后按量表自评，错题按天复习。记录只存在你的浏览器里，不联网。</p>
<ul class="facts"><li><b>{nq}</b> 道自编题，{ncite} 道引用公开原文</li><li><b>3</b> 种练习：刷题、模拟面试、错题本</li><li><b>0</b> 个对外请求（t5 实测）</li></ul>
<p><a class="btn" href="app.html">单独打开刷题板</a> <a class="btn ghost" href="#tool">在本页试用</a></p>{fig("hero", "黑板上用粉笔画的秒表、题卡和方向盘", "封面插图")}</header>'''
nav = '<nav aria-label="目录"><ol>' + "".join(f'<li><a href="#{i}">{E(t)}</a></li>' for i, t in [("tool", "05 工具"), ("brief", "01 方案"), ("salary", "02 价值"), ("github", "03 项目"), ("principles", "04 七问"), ("scale", "06 规模"), ("risks", "07 风险"), ("models", "08 模型"), ("rounds", "09 迭代"), ("verify", "10 验证")]) + "</ol></nav>"
tool = H("05", "工具：在本页试用", "下面嵌入的是完整的刷题板（app.html）。题库、核心逻辑和页面都在仓库里，可以整个文件夹下载后离线打开（t6：Chromium 用 file:// 打开，刷题、记录、刷新后保留都正常；其他浏览器没测）。", "tool")
tool += '<iframe id="tool-frame" src="app.html" title="面试刷题板（嵌入）" loading="lazy"></iframe>'
tool += '<p class="small"><a href="app.html">单独打开</a> · <a href="data/bank.json">题库 JSON</a> · <a href="data/bank.schema.json">题库 Schema</a> · <a href="lib/drill-core.js">核心逻辑</a> · <a href="samples/sources.json">引用原文摘录</a></p>'
tool += '<h3>练习流程</h3><img class="wide" src="media/flow.svg" alt="流程图：刷题经提交到结果页；模拟面试经准备、作答、量表自评到参考要点；错题本按到期复习；所有记录存本机并可导出" width="980" height="360">'
tool += '<h3>引用了哪些公开资料</h3>' + block(("table", ["来源", "用在", "抓取核对"], [[s["title"], "、".join(q["id"] for q in BANK["questions"] if q.get("source") == s["id"]), sh(SRC.get("fetchedAt", ""))[:16]] for s in SRC.get("sources", [])]))
tool += fig("mock", "黑板上用粉笔画的模拟面试场景：一个人对着空椅子，旁边有计时沙漏和四行评分点", "模拟面试插图") + "</section>"

top3_rows = [[TOP3[0]["name"], "同一串评分（Again、Good×3、Again、Good）分别喂给 FSRS 和本工具的 Leitner", "FSRS 间隔 " + " → ".join(str(x["fsrsDueHours"]) + "h" for x in T3.get("fsrs", {}).get("rows", [])) + "；Leitner " + " → ".join(str(x["leitnerDays"]) + "天" for x in T3.get("fsrs", {}).get("rows", [])), "实测通过（ts-fsrs " + T3.get("tsFsrsVersion", "?") + "）"],
             [TOP3[1]["name"], "用 data/bank.schema.json 校验正式题库，并做 4 个反例", "正式题库通过；字符串答案、缺解析、未知题型被拒；答案下标越界 Schema 查不出，由 drill-core 补查", "实测通过（ajv " + T3.get("ajvVersion", "?") + "）"],
             [TOP3[2]["name"], "把题库导出成 .apkg，再解包读 SQLite", f'{T3A.get("notes")} 条笔记、{T3A.get("cards")} 张卡、标签 {", ".join(T3A.get("tags", []))}；{T3A.get("apkgBytes")} 字节', "实测通过；在 Anki 桌面版导入：受限"]]
cards = "".join(f'<figure class="card"><img src="diagrams/repo-{r["rank"]:02d}.svg" alt="{E(r["name"])} 项目卡：{E(r["status"])}，总分 {r["score"]}" width="640" height="430" loading="lazy"><figcaption><a href="https://github.com/{E(r["name"])}">{E(r["name"])}</a> · 证据：{E(r["ev"])} · 试跑：<code>{E(r["cmd"])}</code></figcaption></figure>' for r in repos)
gh = H("03", "GitHub 项目：20 个，逐个核验最新 commit", f"核验时间 {QF} – {QT[11:]}（上海时间），通过 GitHub 接口读仓库信息和最新一次提交。评分：适配 40 + 协同 25 + 追踪恢复 25 + 维护许可 10（打分是推断）。", "github")
gh += '<img class="wide" src="media/scores.svg" alt="20 个仓库的总分条形图，前三是 ts-fsrs、ajv、genanki" width="980" height="580">'
gh += block(("table", ["#", "仓库", "最新 commit", "日期", "★", "许可", "分", "状态", "核心机制"], [[r["rank"], r["name"], r["sha"], r["date"], r["stars"], r["lic"], r["score"], r["status"], r["mech"]] for r in repos]))
gh += "<h3>Top 3 实测</h3>" + block(("table", ["项目", "做了什么", "结果", "状态"], top3_rows))
gh += '<p class="small">Anki 桌面版导入受限，可复制命令：<code>cd trials &amp;&amp; .venv/bin/python t3_genanki.py</code>，然后在 Anki 里「文件 → 导入」选 trials/out/drill-board.apkg。</p>'
gh += "<h3>首轮失败与修复</h3>" + block(("table", ["测试", "首轮发现", "原因", "处理", "类型"], [[x["test"], x["first"], x["cause"], x["fix"], x["type"]] for x in FR]))
gh += '<h3>最值得移植的一项机制</h3><p class="note">ajv 的 Schema 校验 + drill-core 的跨字段补查：任何题包（包括以后卖的扩展包）加载前先过两道检查，Schema 管结构，代码管“答案下标是否在选项范围内”“引用的来源是否存在”这类跨字段规则。t3 用答案下标越界证明了只靠 Schema 不够。车机的配置包、OTA 下发的界面配置也可以照这个分工做检查。</p>'
gh += '<h3>20 张项目卡</h3><div class="cards">' + cards + "</div>"
gh += "<h3>没有纳入的候选</h3>" + block(("table", ["仓库", "原因"], [[a, b] for a, b in EXCLUDED])) + "</section>"

risks = H("07", "20 项风险：方向 21 × HMI 主线", "每一项写本方向的做法，以及在 HMI 主线工作里的对应。", "risks") + block(("table", ["#", "风险", "本方向的做法", "HMI 对应"], [[f"{i + 1:02d}", a, b, c] for i, (a, b, c) in enumerate(RISKS)])) + "</section>"
models = H("08", "20 个思维模型核对", "逐项对照网站内容；另补 6 个。", "models") + block(("table", ["#", "模型", "在方向 21 的落点", "在哪里看"], [[f"{i + 1:02d}", a, b, c] for i, (a, b, c) in enumerate(MODELS)])) + "<h3>补充模型</h3><ul>" + "".join(f"<li><b>{E(a)}</b>：{E(b)}</li>" for a, b in EXTRA) + "</ul>" + fig("boxes", "黑板上用粉笔画的五个盒子和箭头，表示间隔复习", "错题盒子插图") + "</section>"
rounds = H("09", "去 AI 味：5 轮迭代记录", "每轮写发现、改动和检查结果。原始记录见 iterations/ROUND_LOG.md。", "rounds") + '<ol class="rounds">' + "".join(f'<li><b>R{x["r"]} · {E(x["title"])}</b><p>发现：{E(x["found"])}</p><p>改动：{E(x["change"])}</p><p>检查：{E(x["result"])}</p></li>' for x in ROUNDS) + "</ol></section>"
def tline(d, extra=""):
    return f'{d.get("pass")}/{d.get("total")}{extra}' if d else "未运行"
ver_rows = [["t1 核心逻辑（Node）", tline(T1, f'，其中反例 {T1.get("neg")} 个'), "trials/t1_result.json"],
            ["t2 题库检查 + 引用对账", tline(T2), "trials/t2_result.json"],
            ["t3 ajv + ts-fsrs", tline(T3), "trials/t3_result.json"],
            ["t3 genanki 导出", f'{T3A.get("notes")} 条笔记 / {T3A.get("cards")} 张卡', "trials/t3_genanki_result.json"],
            ["t5 页面工具（本地 Chromium）", tline(T5, "；axe 5 个状态和首页 0 违规"), "trials/t5_result.json"],
            ["t5 页面工具（线上 GitHub Pages）", tline(T5L), "trials/t5_live_result.json"],
            ["shot21 截图 + 文案检查", tline(SHOT), "trials/shot21_result.json"],
            ["shot21（线上）", tline(SHOTL), "trials/shot21_live_result.json"],
            ["t6 离线打开（file://）", tline(J("trials/t6_result.json")), "trials/t6_result.json"],
            ["测试浏览器", (T5.get("ua") or "").replace("Mozilla/5.0 ", "")[:90], "trials/t5_result.json"],
            ["Anki 桌面版导入 .apkg", "受限，等你验证", "—"],
            ["闲鱼 / 小红书上架", "受限，等你决定", "—"]]
verify = H("10", "验证", "所有结果都来自本目录 trials/ 下的脚本，可以重跑。", "verify") + '<img class="wide" src="media/tests.svg" alt="测试结果条形图" width="980" height="340">' + block(("table", ["检查", "结果", "原始记录"], ver_rows)) + "</section>"
page = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>方向 21｜面试刷题板：游戏交互 × HMI 刷题与模拟面试</title><meta name="description" content="游戏交互与 HMI 设计岗的网页刷题和模拟面试工具，含 ①–⑤ 落地方案、20 个仓库核验和测试记录。"><link rel="stylesheet" href="styles.css"></head>
<body><a class="skip" href="#main">跳到正文</a><div class="frame">{hero}{nav}<main id="main">{tool}{sec(SEC["brief"])}{sec(SEC["salary"])}{gh}{sec(SEC["principles"])}{sec(SEC["scale"])}{risks}{models}{rounds}{verify}</main>
<footer class="foot"><p>题库自编；示例数据由测试脚本生成。价格是建议值，判断标推断。时间均为上海时间（UTC+8）。插图为 AI 生成。代码 MIT 许可。</p><p><a href="{REPO}">GitHub 仓库</a> · <a href="report.md">完整报告 report.md</a></p></footer></div>
<script src="assets/img-data.js"></script><script>document.querySelectorAll("img[data-img]").forEach(function(i){{var s=(window.IMG||{{}})[i.getAttribute("data-img")];if(s)i.src=s;}});</script></body></html>'''
(ROOT / "index.html").write_text(page, encoding="utf-8")

def md_table(h, rows): return "| " + " | ".join(map(str, h)) + " |\n|" + "---|" * len(h) + "\n" + "".join("| " + " | ".join(str(c).replace("|", "｜") for c in r) + " |\n" for r in rows) + "\n"
def md_sec(s):
    o = [f'## {s["no"]} {s["title"]}\n\n{s["lead"]}\n']
    for b in s["blocks"]:
        if b[0] == "h3": o.append(f"### {b[1]}\n")
        elif b[0] in ("p", "note"): o.append(b[1] + "\n")
        elif b[0] == "ul": o.append("".join(f"- {i}\n" for i in b[1]))
        elif b[0] == "table": o.append(md_table(b[1], b[2]))
    return "\n".join(o)
md = [f"# 方向 21｜网页版刷题 / 测评 / 模拟面试：面试刷题板 — 完整报告\n\n在线页面：{LIVE}\n刷题板：{LIVE}app.html\n仓库：{REPO}\n\n> 题库 {nq} 道全部自编，{ncite} 道引用公开原文（见 samples/sources.json）；价格为建议值，判断标推断。时间均为上海时间。\n"]
md.append(md_sec(SEC["brief"])); md.append(md_sec(SEC["salary"]))
md.append(f"## 03 GitHub 项目（20 个）\n\n核验时间 {QF} – {QT[11:]}。\n\n" + md_table(["#", "仓库", "commit", "日期", "★", "许可", "分", "状态", "核心机制"], [[r["rank"], r["name"], r["sha"], r["date"], r["stars"], r["lic"], r["score"], r["status"], r["mech"]] for r in repos]))
md.append("### Top 3 实测\n\n" + md_table(["项目", "做了什么", "结果", "状态"], top3_rows))
md.append("### 首轮失败与修复\n\n" + md_table(["测试", "首轮发现", "原因", "处理", "类型"], [[x["test"], x["first"], x["cause"], x["fix"], x["type"]] for x in FR]))
md.append("### 没有纳入\n\n" + md_table(["仓库", "原因"], EXCLUDED))
md.append(md_sec(SEC["principles"])); md.append(md_sec(SEC["scale"]))
md.append("## 07 风险\n\n" + md_table(["#", "风险", "做法", "HMI 对应"], [[i + 1, a, b, c] for i, (a, b, c) in enumerate(RISKS)]))
md.append("## 08 思维模型\n\n" + "".join(f"- **{a}**：{b}（{c}）\n" for a, b, c in MODELS) + "".join(f"- 补充 · **{a}**：{b}\n" for a, b in EXTRA))
md.append("## 09 去 AI 味\n\n" + "".join(f"- R{x['r']} {x['title']}：{x['found']} → {x['change']}（{x['result']}）\n" for x in ROUNDS))
md.append("## 10 验证\n\n" + md_table(["检查", "结果", "原始记录"], ver_rows))
(ROOT / "report.md").write_text("\n".join(md), encoding="utf-8")
print("built", len(repos), "top3", [r["name"] for r in TOP3], len(page), "rounds", len(ROUNDS))
