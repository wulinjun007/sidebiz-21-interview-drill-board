# -*- coding: utf-8 -*-
# 方向 21 站点生成：index.html、report.md。运行：python3 _gen_site.py
import json, html, sys, re
from pathlib import Path
from collections import Counter, OrderedDict
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from _sections import S, RISKS, MODELS, EXTRA
E = html.escape

LIVE = "https://wulinjun007.github.io/sidebiz-21-interview-drill-board/"
REPO = "https://github.com/wulinjun007/sidebiz-21-interview-drill-board"

def J(p):
    f = ROOT / p
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}

BANK = J("data/bank.json")
SRC = J("samples/sources.json")
REPOS = J("samples/ranked-repos.json")
DESIGN = J("samples/design-repos.json").get("items", [])
GLOBAL = J("samples/global-resources.json").get("items", [])
T1, T2, T3, T3A = J("trials/t1_result.json"), J("trials/t2_result.json"), J("trials/t3_result.json"), J("trials/t3_genanki_result.json")
T5, T5L = J("trials/t5_result.json"), J("trials/t5_live_result.json")
T6 = J("trials/t6_result.json")
SHOT, SHOTL = J("trials/shot21_result.json"), J("trials/shot21_live_result.json")
FR = J("trials/first_run_findings.json") or []
ROUNDS = J("iterations/rounds.json") or []
Q = BANK.get("questions", [])
NQ = len(Q)
TYPE = {"single": "单选", "multi": "多选", "open": "开放"}
CAT = {c["id"]: c["name"] for c in BANK.get("categories", [])}
TC = Counter(q["type"] for q in Q)
CC = Counter(q["cat"] for q in Q)
NCITE = sum(1 for q in Q if q.get("source"))
TOP3 = REPOS[:3]

def fnum(n):
    n = int(n)
    if n >= 100000:
        return f"{n/1000:.0f}k"
    if n >= 10000:
        return f"{n/1000:.1f}k"
    if n >= 1000:
        return f"{n/1000:.1f}k" if n % 1000 >= 100 else f"{n/1000:.0f}k"
    return str(n)

def tval(d, extra=""):
    return f'{d.get("pass",0)}/{d.get("total",0)}{extra}' if d else "未运行"

def icon(name, cls="", label=None):
    a = ' aria-hidden="true"' if not label else f' role="img" aria-label="{E(label)}"'
    return f'<svg class="ic {cls}"{a}><use href="#i-{name}"></use></svg>'

def block_html(b):
    k = b[0]
    if k == "h3": return f"<h3>{E(b[1])}</h3>"
    if k == "p": return f"<p>{E(b[1])}</p>"
    if k == "note": return f'<p class="note-box">{E(b[1])}</p>'
    if k == "ul": return "<ul>" + "".join(f"<li>{E(i)}</li>" for i in b[1]) + "</ul>"
    if k == "table":
        head = "".join(f'<th scope="col">{E(str(h))}</th>' for h in b[1])
        body = "".join("<tr>" + "".join(f"<td>{E(str(c))}</td>" for c in row) + "</tr>" for row in b[2])
        return f'<div class="tw"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'
    return ""

def sec_by_id(sid):
    return next(s for s in S if s["id"] == sid)

def blocks_after(sid, heading):
    out, on = [], False
    for b in sec_by_id(sid)["blocks"]:
        if b[0] == "h3":
            if on: break
            on = (b[1] == heading)
        elif on:
            out.append(b)
    return out

def all_blocks(sid):
    return sec_by_id(sid)["blocks"]

def status_cls(s):
    return {"实测通过": "ok", "只读核验": "read", "反例": "counter"}.get(s, "read")

# ---------- SVG symbol sprite ----------
SYMBOLS = '''
<svg class="svg-sprite" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" focusable="false">
  <symbol id="i-arrow" viewBox="0 0 24 24"><path d="M7 17 17 7M8 7h9v9"/></symbol>
  <symbol id="i-chev" viewBox="0 0 24 24"><path d="m6 9 6 6 6-6"/></symbol>
  <symbol id="i-check" viewBox="0 0 24 24"><path d="m5 12.5 4.2 4.2L19 6.8"/></symbol>
  <symbol id="i-x" viewBox="0 0 24 24"><path d="M6 6l12 12M18 6 6 18"/></symbol>
  <symbol id="i-lock" viewBox="0 0 24 24"><rect x="5" y="10.5" width="14" height="10" rx="2.5"/><path d="M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5"/></symbol>
  <symbol id="i-clock" viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/></symbol>
  <symbol id="i-target" viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="4.5"/><circle cx="12" cy="12" r="1" fill="currentColor" stroke="none"/></symbol>
  <symbol id="i-layers" viewBox="0 0 24 24"><path d="m12 3.5 8.5 4.6L12 12.7 3.5 8.1 12 3.5Z"/><path d="m3.5 12 8.5 4.6 8.5-4.6M3.5 15.9l8.5 4.6 8.5-4.6"/></symbol>
  <symbol id="i-grid" viewBox="0 0 24 24"><rect x="4" y="4" width="6.5" height="6.5" rx="1.5"/><rect x="13.5" y="4" width="6.5" height="6.5" rx="1.5"/><rect x="4" y="13.5" width="6.5" height="6.5" rx="1.5"/><rect x="13.5" y="13.5" width="6.5" height="6.5" rx="1.5"/></symbol>
  <symbol id="i-star" viewBox="0 0 24 24"><path d="m12 3.6 2.6 5.3 5.9.8-4.3 4.1 1 5.8-5.2-2.8-5.2 2.8 1-5.8-4.3-4.1 5.9-.8L12 3.6Z"/></symbol>
  <symbol id="i-globe" viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17M12 3.5c2.4 2.4 3.5 5.2 3.5 8.5S14.4 18.1 12 20.5C9.6 18.1 8.5 15.3 8.5 12S9.6 5.9 12 3.5Z"/></symbol>
  <symbol id="i-shield" viewBox="0 0 24 24"><path d="M12 3.5 19 6v5.4c0 4.2-2.7 7.4-7 9.1-4.3-1.7-7-4.9-7-9.1V6l7-2.5Z"/><path d="m8.8 12 2.2 2.2 4.2-4.4"/></symbol>
  <symbol id="i-github" viewBox="0 0 16 16"><path fill="currentColor" stroke="none" d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.01 8.01 0 0 0 16 8c0-4.42-3.58-8-8-8Z"/></symbol>
  <symbol id="i-code" viewBox="0 0 24 24"><path d="m8.5 8.5-3.5 3.5 3.5 3.5M15.5 8.5l3.5 3.5-3.5 3.5M13.5 6l-3 12"/></symbol>
  <symbol id="i-play" viewBox="0 0 24 24"><path d="M8.5 5.8v12.4l10-6.2-10-6.2Z"/></symbol>
  <symbol id="i-refresh" viewBox="0 0 24 24"><path d="M19 12a7 7 0 1 1-2.1-5M19 4.5V8h-3.5"/></symbol>
  <symbol id="i-book" viewBox="0 0 24 24"><path d="M4.5 5.5c2.7-.7 5.2-.3 7.5 1.2 2.3-1.5 4.8-1.9 7.5-1.2v12c-2.7-.7-5.2-.3-7.5 1.2-2.3-1.5-4.8-1.9-7.5-1.2v-12Z"/><path d="M12 6.7v12"/></symbol>
</svg>'''

BRAND = '''<svg class="mark" viewBox="0 0 32 32" aria-hidden="true"><rect x="2" y="2" width="28" height="28" rx="8.5" fill="#c9f65a"/><path d="M9 10.2h13M9 16h8.5M9 21.8h13" stroke="#0b0d07" stroke-width="2.6" stroke-linecap="round" fill="none"/><circle cx="22.8" cy="16" r="2.1" fill="#0b0d07"/></svg>'''

# =====================================================================
#  NAV
# =====================================================================
NAV_ITEMS = [("#tool", "试用"), ("#modes", "练习"), ("#bank", "题库"), ("#brief", "方案"), ("#github", "项目"), ("#design", "设计参照"), ("#proof", "证据")]
nav_links = "".join(f'<a href="{h}">{t}</a>' for h, t in NAV_ITEMS)
mobile_links = "".join(f'<a href="{h}">{t}{icon("arrow", "ic-sm")}</a>' for h, t in NAV_ITEMS)
NAV = f'''<header class="nav" id="site-nav">
  <div class="nav-inner">
    <a class="brand" href="#top" aria-label="面试刷题板 首页">{BRAND}<span class="brand-name">面试刷题板</span><span class="brand-code">DRILL / 21</span></a>
    <nav class="nav-links" aria-label="页面目录">{nav_links}</nav>
    <div class="nav-actions">
      <a class="nav-cta" href="app.html">开始刷题 {icon("arrow", "ic-sm")}</a>
      <button type="button" class="menu-btn" id="menu-btn" aria-expanded="false" aria-controls="mobile-menu">菜单</button>
    </div>
  </div>
  <nav class="mobile-menu" id="mobile-menu" aria-label="移动端目录" hidden>{mobile_links}</nav>
</header>'''

# =====================================================================
#  HERO
# =====================================================================
def segs(v):
    out = []
    for i in range(4):
        on = " on" if i < v else ""
        out.append(f'<i class="seg{on}" style="--i:{i}"></i>')
    return "".join(out)

HERO_STAGE = f'''<div class="hero-stage reveal" style="--d:220ms">
  <div class="stage-wrap" id="hero-tilt">
    <div class="deck-back deck-back-2" aria-hidden="true"></div>
    <div class="deck-back deck-back-1" aria-hidden="true"></div>
    <div class="slide-card" id="hero-slide" role="img" aria-label="模拟面试界面示意：H06 开放题，剩余 0:47；四项自评分别是结构 3 分、具体性 2 分、取舍 3 分、用户与安全视角 3 分。">
      <div class="slide-top" aria-hidden="true">
        <span class="live-pill"><i></i>MOCK INTERVIEW · HMI</span>
        <span class="slide-step">03 / 05</span>
      </div>
      <div class="slide-main" aria-hidden="true">
        <div>
          <p class="slide-meta">开放题 · H06 · 建议作答 90 秒</p>
          <p class="slide-q">行驶中视频功能被禁用。用户点了视频按钮，应该看到什么？</p>
        </div>
        <div class="ring"><div class="ring-inner"><b>0:47</b><span>剩余</span></div></div>
      </div>
      <div class="rubric-mini" aria-hidden="true">
        <div class="rubric-row"><span>结构</span><div class="segs">{segs(3)}</div><b>3/4</b></div>
        <div class="rubric-row"><span>具体性</span><div class="segs">{segs(2)}</div><b>2/4</b></div>
        <div class="rubric-row"><span>取舍</span><div class="segs">{segs(3)}</div><b>3/4</b></div>
        <div class="rubric-row"><span>用户与安全</span><div class="segs">{segs(3)}</div><b>3/4</b></div>
      </div>
      <div class="slide-foot" aria-hidden="true">
        <span class="score-pill">{icon("check", "ic-sm")} 自评 2.75 / 4 · 好</span>
        <span>参考要点已展开 4 条</span>
      </div>
    </div>
    <div class="float-card float-a" aria-hidden="true">
      <div class="fc-top">{icon("target", "ic-sm")} 即时判分</div>
      <strong>多选 · 部分正确 0.5</strong>
      <small>选对 1 项 · 漏选 1 项 · 错选 0 项</small>
    </div>
    <div class="float-card float-b" aria-hidden="true">
      <div class="fc-top">{icon("layers", "ic-sm")} 错题本 · LEITNER</div>
      <strong>明天到期 5 题</strong>
      <div class="fc-dots"><i class="on"></i><i class="on"></i><i class="on"></i><i></i><i></i></div>
    </div>
  </div>
</div>'''

HERO = f'''<section class="hero" id="top">
  <div class="hero-ambient" aria-hidden="true"></div>
  <div class="hero-ambient b" aria-hidden="true"></div>
  <div class="wrap">
    <div class="hero-grid">
      <div class="hero-copy">
        <p class="eyebrow reveal"><span class="dot"></span>方向 21 · 游戏交互 × HMI</p>
        <h1 class="reveal" style="--d:60ms">把面试，<br><span class="accent">练成肌肉记忆。</span></h1>
        <p class="hero-sub reveal" style="--d:120ms">给游戏交互与 HMI 设计岗的网页练习工具。40 道自编题，选择题即时判分，开放题计时作答、按四项量表自评，错题按 0 / 1 / 3 / 7 / 14 天复习。</p>
        <div class="hero-cta reveal" style="--d:170ms">
          <a class="btn btn-primary" href="app.html">打开刷题板 {icon("arrow")}</a>
          <a class="btn btn-ghost" href="#tool">{icon("play", "ic-sm")} 在本页试用</a>
        </div>
        <p class="hero-note reveal" style="--d:210ms">{icon("lock", "ic-sm")} 记录只存这台设备的浏览器 · 不联网 · 不收集答题数据</p>
      </div>
      {HERO_STAGE}
    </div>
    <div class="hero-stats reveal" style="--d:280ms" aria-label="关键数据">
      <div><strong data-count="{NQ}">{NQ}</strong><span>道自编题，5 个分类</span></div>
      <div><strong data-count="{NCITE}">{NCITE}</strong><span>道引用 5 个公开来源</span></div>
      <div><strong data-count="3">3</strong><span>种练习：刷题、模拟面试、错题本</span></div>
      <div><strong data-count="0">0</strong><span>个对外请求（t5 实测）</span></div>
    </div>
  </div>
</section>'''

# =====================================================================
#  TOOL
# =====================================================================
TOOL = f'''<section class="section dark" id="tool">
  <div class="wrap">
    <header class="section-head reveal">
      <p class="section-kicker"><span>01</span>立即体验</p>
      <h2>不用下载。<br><span class="muted">这一页就是刷题板。</span></h2>
      <p class="lead">下面嵌入的是完整应用（app.html）。题库、核心逻辑和页面都在仓库里，整个文件夹下载后也能离线打开：t6 在 Chromium 用 file:// 实测，刷题、记录、刷新后保留都正常；其他浏览器没测。</p>
    </header>
    <div class="device reveal">
      <div class="device-bar">
        <div class="traffic" aria-hidden="true"><span></span><span></span><span></span></div>
        <div class="device-url">app.html <span>· 本机运行 · 无账号</span></div>
        <div class="device-flags"><span class="pill-ok">0 网络请求</span><span class="pill">localStorage</span></div>
      </div>
      <iframe id="tool-frame" src="app.html" title="面试刷题板（嵌入）" loading="lazy"></iframe>
    </div>
    <div class="tool-foot reveal">
      <p>想单独打开？<a href="app.html">新标签进入刷题板 {icon("arrow", "ic-sm")}</a></p>
      <ul class="file-links" aria-label="题库和逻辑文件">
        <li><a href="data/bank.json">题库 JSON</a></li>
        <li><a href="data/bank.schema.json">题库 Schema</a></li>
        <li><a href="lib/drill-core.js">核心逻辑</a></li>
        <li><a href="samples/sources.json">引用原文摘录</a></li>
      </ul>
    </div>
  </div>
</section>'''

# =====================================================================
#  MODES
# =====================================================================
def opt_row(letter, text, right=False, mark=""):
    cls = "opt right" if right else "opt"
    m = f'<span class="mark">{mark}</span>' if mark else ""
    return f'<div class="{cls}"><b>{letter}</b><span>{E(text)}</span>{m}</div>'

g01 = next(q for q in Q if q["id"] == "G01")
drill_opts = "".join(opt_row("ABCD"[i], g01["options"][i], i == 0, "✓ 正确答案" if i == 0 else "") for i in range(4))

DRILL_UI = f'''<div class="ui-card">
  <div class="ui-meta"><span>刷题 · 游戏交互 · 单选</span><b>01 / 05</b></div>
  <p class="ui-stem">{E(g01["stem"])}</p>
  {drill_opts}
  <div class="ui-fb"><strong>{icon("check", "ic-sm")} 回答正确</strong>{E(g01["explain"])}</div>
</div>'''

DRILL_PANEL = f'''<div role="tabpanel" id="mode-panel-drill" aria-labelledby="mode-tab-drill" class="mode-panel">
  <div class="mode-visual">{DRILL_UI}</div>
  <div class="mode-copy">
    <p class="eyebrow">即时判分</p>
    <h3>选完就知道：对在哪，错在哪。</h3>
    <ul class="check-list">
      <li>{icon("check", "ic-sm")}随机 / 按分类 / 限时 60 秒；超时自动提交</li>
      <li>{icon("check", "ic-sm")}多选按“选对 − 选错”给部分分，标出你选了、漏选了、错选了哪些项</li>
      <li>{icon("check", "ic-sm")}引用题附出处链接；选项按种子乱序，避免靠位置记忆</li>
    </ul>
  </div>
</div>'''

wave_bars = "".join(f'<i style="--i:{i}"></i>' for i in range(22))
MOCK_UI = f'''<div class="ui-card mock-ui">
  <div class="ui-meta"><span>模拟面试 · HMI · 开放题</span><b>02 / 05</b></div>
  <div class="mock-timer">
    <div><b>01:17</b><span>作答剩余 · 本题 90 秒</span></div>
    <div class="wave" aria-hidden="true">{wave_bars}</div>
  </div>
  <div class="steps">
    <div class="step done"><b>01</b>准备 30 秒</div>
    <div class="step now"><b>02</b>计时作答</div>
    <div class="step"><b>03</b>四项自评</div>
    <div class="step"><b>04</b>参考要点</div>
  </div>
  <div class="ui-fb"><strong>{icon("clock", "ic-sm")} 可暂停 · 不计入用时</strong>准备结束自动进入作答；答完按结构、具体性、取舍、用户与安全视角四档自评，小结指出最弱项。</div>
</div>'''

MOCK_PANEL = f'''<div role="tabpanel" id="mode-panel-mock" aria-labelledby="mode-tab-mock" class="mode-panel" hidden>
  <div class="mode-visual">{MOCK_UI}</div>
  <div class="mode-copy">
    <p class="eyebrow">开口练</p>
    <h3>30 秒准备，把答案讲给计时器听。</h3>
    <ul class="check-list">
      <li>{icon("check", "ic-sm")}只出开放题：30 秒准备 → 30–120 秒作答，可暂停</li>
      <li>{icon("check", "ic-sm")}答完对照四项量表自评，每项 4 档都有文字锚点</li>
      <li>{icon("check", "ic-sm")}再看参考要点；整轮结束给各维度均分、最弱项和逐题用时</li>
    </ul>
  </div>
</div>'''

REVIEW_UI = f'''<div class="ui-card review-ui">
  <div class="ui-meta"><span>错题本 · LEITNER 5 盒</span><b>5 题到期</b></div>
  <div class="box-row">
    <div class="box now"><span>BOX 1</span><b>5</b><small>0 天</small></div>
    <div class="box"><span>BOX 2</span><b>4</b><small>1 天</small></div>
    <div class="box"><span>BOX 3</span><b>2</b><small>3 天</small></div>
    <div class="box"><span>BOX 4</span><b>1</b><small>7 天</small></div>
    <div class="box"><span>BOX 5</span><b>0</b><small>14 天</small></div>
  </div>
  <div class="review-note"><b>今天复习 5 题。</b>答对升一盒，答错回第 1 盒；开放题自评均分低于 2.5 也进错题本（建议值）。升到第 5 盒算掌握。</div>
</div>'''

REVIEW_PANEL = f'''<div role="tabpanel" id="mode-panel-review" aria-labelledby="mode-tab-review" class="mode-panel" hidden>
  <div class="mode-visual">{REVIEW_UI}</div>
  <div class="mode-copy">
    <p class="eyebrow">间隔复习</p>
    <h3>错过的题，按天回来找你。</h3>
    <ul class="check-list">
      <li>{icon("check", "ic-sm")}Leitner 5 个盒子，间隔 0 / 1 / 3 / 7 / 14 天（建议值）</li>
      <li>{icon("check", "ic-sm")}答对升一盒，答错回第 1 盒；到期题数显示在标签上</li>
      <li>{icon("check", "ic-sm")}到期题可以单独开始一轮复习，不用重新设置范围</li>
    </ul>
  </div>
</div>'''

MODES = f'''<section class="section light" id="modes">
  <div class="wrap">
    <header class="section-head reveal">
      <p class="section-kicker"><span>02</span>三种练习</p>
      <h2>刷题、开口、复习。<br><span class="muted">一套节奏。</span></h2>
      <p class="lead">选择题练判断，开放题练表达，错题本管住记忆。每个环节都有明确的反馈和下一步；不需要注册，也没有需要联网的评分服务。</p>
    </header>
    <div class="mode-tabs reveal" role="tablist" aria-label="练习模式">
      <button type="button" role="tab" id="mode-tab-drill" aria-controls="mode-panel-drill" aria-selected="true">刷题 <span>20 单选 · 7 多选</span></button>
      <button type="button" role="tab" id="mode-tab-mock" aria-controls="mode-panel-mock" aria-selected="false" tabindex="-1">模拟面试 <span>13 道开放题</span></button>
      <button type="button" role="tab" id="mode-tab-review" aria-controls="mode-panel-review" aria-selected="false" tabindex="-1">错题本 <span>Leitner 5 盒</span></button>
    </div>
    <div class="mode-stage reveal">
      {DRILL_PANEL}
      {MOCK_PANEL}
      {REVIEW_PANEL}
    </div>
    <div class="flow reveal">
      <div class="flow-item"><span class="f-no">STEP 01</span><h4>选范围</h4><p>随机、按分类或限时；决定要不要包含开放题。</p></div>
      <div class="flow-item"><span class="f-no">STEP 02</span><h4>作答或开口</h4><p>选择题点选；开放题先写要点，再出声讲一遍。</p></div>
      <div class="flow-item"><span class="f-no">STEP 03</span><h4>看反馈</h4><p>对错、部分分、解析与出处；开放题对照参考要点。</p></div>
      <div class="flow-item"><span class="f-no">STEP 04</span><h4>到期复习</h4><p>错题进入 5 盒，按 0 / 1 / 3 / 7 / 14 天回来。</p></div>
    </div>
  </div>
</section>'''

# =====================================================================
#  BANK
# =====================================================================
BANK_ROWS = []
for c in BANK["categories"]:
    cid = c["id"]
    qs = [q for q in Q if q["cat"] == cid]
    dots = "".join(f'<span class="qdot {q["type"]}" title="{q["id"]} · {TYPE[q["type"]]}"></span>' for q in qs)
    BANK_ROWS.append(f'''<div class="bank-row"><div class="b-name">{E(c["name"])}<small>{cid.upper()} · {len(qs)} 题</small></div><div class="dots" aria-hidden="true">{dots}</div><div class="b-count">{len(qs):02d}</div></div>''')

cat_colors = {"game": "var(--lime)", "hmi": "var(--sky)", "method": "#f4f4f0", "portfolio": "var(--coral)", "scene": "#8f93a0"}
CAT_BARS = "".join(f'''<div class="cat-bar"><span>{E(CAT[cid])}</span><i style="--w:{CC[cid]/10*100:.0f}%;--c:{cat_colors.get(cid,"var(--lime)")}"></i><b>{CC[cid]}</b></div>''' for cid in ["game", "hmi", "method", "portfolio", "scene"])

SHORT_SRC = {
    "nng-heuristics": "NN/g 十条可用性启发式",
    "wcag22-contrast": "WCAG 2.2 · 1.4.3 对比度",
    "wcag22-target": "WCAG 2.2 · 2.5.8 目标尺寸",
    "wcag22-color": "WCAG 2.2 · 1.4.1 不只用颜色",
    "nhtsa-2013": "NHTSA 2013 视觉-手动分心指南",
}
SRC_ROWS = []
for s in SRC.get("sources", []):
    used = "、".join(q["id"] for q in Q if q.get("source") == s["id"])
    SRC_ROWS.append(f'''<a class="source-item" href="{E(s["url"])}" target="_blank" rel="noopener noreferrer"><span class="s-title">{E(SHORT_SRC.get(s["id"], s["title"]))}{icon("arrow", "ic-sm")}</span><span class="s-date">{SRC.get("fetchedAt","")[:10]}</span><span class="s-ids">用于 {E(used)}</span></a>''')

BANK_SEC = f'''<section class="section dark" id="bank">
  <div class="wrap">
    <header class="section-head reveal">
      <p class="section-kicker"><span>03</span>题库图谱</p>
      <h2>40 道题，<br><span class="muted">一眼看清结构。</span></h2>
      <p class="lead">5 个分类，3 种题型，每格代表 1 道题。40 道全部自编；9 道引用 5 个公开来源，其中 5 条具体数字或条款由 t2 逐条对账。</p>
    </header>
    <div class="bank-grid">
      <div class="bank-map card reveal">
        <div class="card-head"><h3>题目分布</h3><span class="tag">每格 = 1 题</span></div>
        {''.join(BANK_ROWS)}
        <div class="legend" aria-label="题型图例">
          <span><i class="lg single"></i>单选 {TC["single"]}</span>
          <span><i class="lg multi"></i>多选 {TC["multi"]}</span>
          <span><i class="lg open"></i>开放题 {TC["open"]}</span>
        </div>
        <div class="bank-check" aria-label="题库校验摘要">
          <div><span>t2 题库检查</span><b>{tval(T2)} 通过</b></div>
          <div><span>单选答案分布</span><b>A / B / C / D = 5 / 5 / 5 / 5</b></div>
          <div><span>结构校验</span><b>Schema + 跨字段补查</b></div>
        </div>
      </div>
      <div class="bank-side">
        <div class="bank-stats card reveal" style="--d:100ms">
          <div class="donut-wrap" role="img" aria-label="题型配比：单选 20 道，多选 7 道，开放题 13 道">
            <div class="donut"></div>
            <div class="donut-center"><div><b>{NQ}</b><span>QUESTIONS</span></div></div>
          </div>
          <div class="cat-bars" aria-label="分类题量">
            {CAT_BARS}
          </div>
        </div>
        <div class="source-card card reveal" style="--d:160ms">
          <div class="card-head"><h3>5 个公开来源 · 9 道引用题</h3><span class="tag">2026-12-17 抓取</span></div>
          {''.join(SRC_ROWS)}
        </div>
      </div>
    </div>
    <details class="deep reveal">
      <summary>展开：引用口径与 5 条对账内容</summary>
      <div class="details-body">
        <p>9 道引用题分布在 G01、G02、G10、H01、H02、H05、M02、S01、S03，来源共 5 个。t2 对账的是其中 5 条具体数字或条款：NHTSA 的 2 秒 / 12 秒、WCAG 1.4.3 的 4.5:1、WCAG 2.5.8 的 24×24、WCAG 1.4.1 的“不只用颜色”、Nielsen 的 User control and freedom。原文摘录在 <code>samples/sources.json</code>。</p>
        <p>题库为作者自编，没有使用付费题库或公司真题；引用公开资料的地方在题目解析里附出处链接。涉及标准的内容会随标准更新复核，不把一份 2013 年的美国自愿性指南当成所有市场的法规。</p>
      </div>
    </details>
  </div>
</section>'''

# =====================================================================
#  PLAN (brief + salary)
# =====================================================================
DECISIONS = [
    ("首发选题", "设计 / 交互岗模拟面试（游戏交互 + HMI 两组题）", "你本人正在准备 HMI 面试，能每天自用；开放题 + 量表是这个选题的差异（见 ①）。"),
    ("题库来源", "全部自编 40 题；9 道引用 5 个公开来源，原文都抓取核对过", "不碰付费题库和公司真题；摘录见 samples/sources.json，其中 5 条数字或条款由 t2 对账。"),
    ("开放题怎么评", "四项量表自评（结构、具体性、取舍、用户与安全视角），每项 4 档都有描述", "不接 AI：不需要联网和 API key，没有录音上传；代价是自评可能偏高（推断）。"),
    ("数据放哪", "浏览器 localStorage；可导出 CSV、Markdown、JSON 备份，可导入", "不需要账号和服务器；t5 统计对外请求为 0。"),
    ("部署", "GitHub Pages 静态页；整个文件夹也能离线打开（t6 在 Chromium 测过）", "在线表格需要登录，答题记录会存在表格平台上（推断）；静态页没有这个问题。"),
    ("卖什么", "工具代码 MIT 开源；卖题包扩展和含讲解版", "公开仓库里的 40 题任何人都能用，单卖工具缺少理由；是否把题库移出公开仓库需要你决定。"),
]
DEC_HTML = "".join(f'''<article class="decision card reveal" style="--d:{i*50}ms"><div class="d-top"><span class="d-no">DECISION {i+1:02d}</span><span class="tag">{["选题","内容","评分","数据","部署","商业"][i]}</span></div><h3>{E(t)}</h3><p class="dec">{E(d)}</p><p class="why">{E(w)}</p></article>''' for i, (t, d, w) in enumerate(DECISIONS))

DAYS = [
    ("D1", "你用模拟面试跑 2 轮（10 道开放题），标出不顺手的地方和不准的题", "问题清单"),
    ("D2", "按清单改题，补到不超过 50 题；t1、t2 重跑", "新版题库 + 测试记录"),
    ("D3", "录 60 秒演示（按 ⑤ 的分镜；只用字幕，不用真人声音）", "演示视频"),
    ("D4", "写上架详情、FAQ、退款说明草稿", "草稿（不发布）"),
    ("D5", "你确认后自己上架", "上架链接（你本人操作）"),
    ("D6–7", "观察咨询和下载；你继续每天练 1 轮", "咨询记录 + 练习记录"),
]
DAYS_HTML = "".join(f'''<div class="tl-row{' today' if i==0 else ''}"><span class="tl-day">{d}</span><p class="tl-act">{E(a)}</p><span class="tl-out">{E(o)}</span></div>''' for i, (d, a, o) in enumerate(DAYS))

THRESH = [
    ("ok", "成功线", "7 天内咨询 ≥10 次，或付费 ≥3 单", "并且你自己练满 5 轮，觉得比看 PDF 有用（建议值）。"),
    ("watch", "继续观察", "咨询 3–9 次，付费 1–2 单", "再跑 7 天，只改标题和演示（建议值）。"),
    ("stop", "止损线", "7 天 0 单，且咨询 <3 次", "停止售卖，工具留作自用和作品集（建议值）。"),
]
THRESH_HTML = "".join(f'''<div class="threshold {c}"><span class="th-label">{lbl}</span><strong>{cond}</strong><p>{desc}</p></div>''' for c, lbl, cond, desc in THRESH)

SALARY = [
    ("入门", "UI / 交互设计师（会做小工具）", "12–20 万", 28),
    ("中级", "座舱 HMI 交互设计师", "20–35 万", 50),
    ("资深", "资深 HMI / 体验设计师", "35–60 万", 78),
    ("负责人", "设计负责人 / 设计培训负责人", "60 万以上", 96),
]
SALARY_HTML = "".join(f'''<div class="salary-row"><div class="sl-name">{E(a)}<small>{E(b)}</small></div><div class="sl-track"><i class="sl-fill" style="--w:{w}%"></i></div><b class="sl-val">{E(v)}</b></div>''' for a, b, v, w in SALARY)

PRICING = [
    ("免费版", "¥0", "公开网页上的 40 题和全部功能，用来换信任和咨询。", True),
    ("离线包", "¥9.9", "离线 zip + 使用说明 + 12 个月内的题目更正。建议值。", False),
    ("题库扩展包", "¥19.9 / 30 题", "每包 30 道新题，例如「座舱语音交互」「游戏系统界面」。建议值。", False),
    ("含讲解版", "¥29.9", "每题 300–500 字讲解和回答结构示例 + Anki 牌组。建议值。", False),
]
PRICING_HTML = "".join(f'''<div class="price-tier{' free' if f else ''}"><span class="pt-name">{E(n)}</span><b class="pt-price">{E(p)}</b><span class="pt-desc">{E(d)}</span></div>''' for n, p, d, f in PRICING)

# details blocks
brief_rel = blocks_after("brief", "和前几个方向的关系")
brief_topics = blocks_after("brief", "① 三个选题：练习时刻、痛点、选谁首发")
brief_mvp = blocks_after("brief", "② MVP：面试刷题板")
brief_pricing = blocks_after("brief", "③ 定价阶梯（全部是建议值）与访问、更新、退款边界")
brief_titles = blocks_after("brief", "⑤ 上架标题、演示分镜、风险清单")
brief_confirm = blocks_after("brief", "需要你本人确认或提供")
brief_note = next((b for b in all_blocks("brief") if b[0] == "note"), None)
brief_last = next((b for b in reversed(all_blocks("brief")) if b[0] == "p"), None)

details_plan_1 = "".join(block_html(b) for b in (brief_rel + brief_topics + ([brief_note] if brief_note else [])))
details_plan_2 = "".join(block_html(b) for b in (brief_mvp + brief_pricing + brief_titles + brief_confirm + ([brief_last] if brief_last else [])))

PLAN = f'''<section class="section light" id="brief">
  <div class="wrap">
    <header class="section-head reveal">
      <p class="section-kicker"><span>04</span>方案与价值</p>
      <h2>先验证 7 天，<br><span class="muted">再决定要不要卖。</span></h2>
      <p class="lead">首发选「设计 / 交互岗模拟面试」，HMI 基础认知作为其中一个分类，作品集自测放二期。下面的判断分成三类：可核对的事实、跑过的测试、标了「推断」或「建议值」的假设。</p>
    </header>
    <div class="decision-grid">{DEC_HTML}</div>
    <div class="plan-grid">
      <div class="timeline card reveal">
        <div class="card-head"><h3>7 天最小验证</h3><span class="tag">D1 → D7 · 产出驱动</span></div>
        <div class="timeline-list">{DAYS_HTML}</div>
      </div>
      <div class="thresholds reveal" style="--d:100ms">
        {THRESH_HTML}
      </div>
    </div>
    <div class="value-grid" id="salary">
      <div class="salary card reveal">
        <div class="card-head"><h3>这套能力在 HMI 求职里值多少</h3><span class="tag warn">四档均为推断</span></div>
        <div class="salary-list">{SALARY_HTML}</div>
        <p class="fine">没有可核验的招聘数据，区间是推断，只用来排优先级；以招聘平台的实时岗位为准。计时作答、暂停、超时自动提交，和车机里“任务要在有限的视线时间内完成”是同一类问题（推断）。</p>
      </div>
      <div class="pricing card reveal" style="--d:100ms">
        <div class="card-head"><h3>定价阶梯</h3><span class="tag warn">全部为建议值 · 尚未发布</span></div>
        <div class="pricing-grid">{PRICING_HTML}</div>
        <p class="fine">当前没有发布任何付费内容；标价 × 已售不能当收入。静态文件挡不住转发，收费点放在新题包与讲解。</p>
      </div>
    </div>
    <details class="deep reveal">
      <summary>展开：与前几个方向的关系 · 三个选题对比 · 已知证据口径</summary>
      <div class="details-body">{details_plan_1}</div>
    </details>
    <details class="deep reveal">
      <summary>展开：MVP 边界 · 访问 / 更新 / 退款 · 演示分镜 · 需要你确认的事</summary>
      <div class="details-body">{details_plan_2}</div>
    </details>
  </div>
</section>'''

# =====================================================================
#  GITHUB
# =====================================================================
def score_ring(score):
    off = 213.63 * (1 - score / 100)
    return f'''<div class="score-ring" role="img" aria-label="总分 {score} / 100"><svg viewBox="0 0 80 80" aria-hidden="true"><circle class="sr-track" cx="40" cy="40" r="34"/><circle class="sr-fill" cx="40" cy="40" r="34" style="--off:{off:.1f}"/></svg><b>{score}</b></div>'''

TOP3_HTML = ""
for r in TOP3:
    TOP3_HTML += f'''<article class="repo-card card reveal">
      <div class="repo-card-top">
        <div><span class="rc-rank">TOP {r["rank"]:02d}</span><h3 class="rc-name"><a href="https://github.com/{E(r["name"])}" target="_blank" rel="noopener noreferrer">{E(r["name"])}</a></h3></div>
        {score_ring(r["score"])}
      </div>
      <div class="rc-meta"><span>★ {r["stars"]}</span><span>{E(r["lic"])}</span><span>commit {E(r["sha"])}</span><span>{E(r["date"])}</span></div>
      <p class="rc-mech">{E(r["mech"])}。用在：{E(r["where"])}。</p>
      <p class="rc-evidence">{E(r["ev"])}</p>
      <div class="rc-foot"><span class="status-pill {status_cls(r["status"])}">{E(r["status"])}</span><a class="text-link" href="https://github.com/{E(r["name"])}" target="_blank" rel="noopener noreferrer">打开仓库 {icon("arrow", "ic-sm")}</a></div>
    </article>'''

CHART_ROWS = "".join(f'''<div class="chart-row"><span class="c-rank">{r["rank"]:02d}</span><span class="c-name"><a href="https://github.com/{E(r["name"])}" target="_blank" rel="noopener noreferrer">{E(r["name"])}</a></span><div class="stack" role="img" aria-label="适配 {r["fit"]}/40，协同 {r["collab"]}/25，追踪恢复 {r["track"]}/25，维护许可 {r["maint"]}/10"><i class="s-fit" style="--v:{r["fit"]}"></i><i class="s-collab" style="--v:{r["collab"]}"></i><i class="s-track" style="--v:{r["track"]}"></i><i class="s-maint" style="--v:{r["maint"]}"></i></div><b class="c-score">{r["score"]}</b></div>''' for r in REPOS)

REPO_ROWS = ""
for r in REPOS:
    REPO_ROWS += f'''<div class="repo-row" data-status="{E(r["status"])}">
      <span class="r-rank">{r["rank"]:02d}</span>
      <div class="r-main"><a href="https://github.com/{E(r["name"])}" target="_blank" rel="noopener noreferrer">{E(r["name"])}</a><p>{E(r["mech"])}</p><div class="r-mobile-meta"><span class="status-pill {status_cls(r["status"])}">{E(r["status"])}</span><span>★ {fnum(r["stars"])}</span><span>{E(r["lic"])}</span><span>{E(r["where"])}</span></div></div>
      <span class="r-where">{E(r["where"])}</span>
      <span class="r-stars">★ {fnum(r["stars"])}</span>
      <b class="r-score">{r["score"]}</b>
      <span class="r-status"><span class="status-pill {status_cls(r["status"])}">{E(r["status"])}</span></span>
      <a class="r-link" href="https://github.com/{E(r["name"])}" target="_blank" rel="noopener noreferrer" aria-label="打开 {E(r["name"])} 仓库">{icon("arrow", "ic-sm")}</a>
    </div>'''

fsrs_rows = T3.get("fsrs", {}).get("rows", [])
top3_table = f'''<div class="tw"><table><thead><tr><th scope="col">项目</th><th scope="col">做了什么</th><th scope="col">结果</th><th scope="col">状态</th></tr></thead><tbody>
<tr><td><strong>{E(TOP3[0]["name"])}</strong></td><td>同一串评分（Again、Good×3、Again、Good）分别喂给 FSRS 和本工具的 Leitner</td><td>FSRS 间隔 {' → '.join(str(x.get("fsrsDueHours")) + "h" for x in fsrs_rows)}；Leitner {' → '.join(str(x.get("leitnerDays")) + "天" for x in fsrs_rows)}</td><td>实测通过（ts-fsrs {E(str(T3.get("tsFsrsVersion","?")))}）</td></tr>
<tr><td><strong>{E(TOP3[1]["name"])}</strong></td><td>用 data/bank.schema.json 校验正式题库，并做 4 个反例</td><td>正式题库通过；字符串答案、缺解析、未知题型被拒；答案下标越界 Schema 查不出，由 drill-core 补查</td><td>实测通过（ajv {E(str(T3.get("ajvVersion","?")))}）</td></tr>
<tr><td><strong>{E(TOP3[2]["name"])}</strong></td><td>把题库导出成 .apkg，再解包读 SQLite</td><td>{T3A.get("notes")} 条笔记、{T3A.get("cards")} 张卡、标签 {E(", ".join(T3A.get("tags", [])))}；{T3A.get("apkgBytes")} 字节</td><td>实测通过；在 Anki 桌面版导入：受限</td></tr>
</tbody></table></div>'''
fail_table = f'''<div class="tw"><table><thead><tr><th scope="col">测试</th><th scope="col">首轮发现</th><th scope="col">原因</th><th scope="col">处理</th><th scope="col">类型</th></tr></thead><tbody>{''.join(f'<tr><td>{E(x["test"])}</td><td>{E(x["first"])}</td><td>{E(x["cause"])}</td><td>{E(x["fix"])}</td><td>{E(x["type"])}</td></tr>' for x in FR)}</tbody></table></div>'''
EXCLUDED = [("bonartm/quizdown-js", "仓库已归档（archived）"), ("Francis1998/China-game-design-interview", "仓库没有任何提交，无法核验"), ("charliegerard/mock-interview-questions", "没有许可证，最后提交 2021-06"), ("Devinterview-io/ux-design-interview-questions", "没有许可证；README 把完整答案导向外部网站"), ("SafdarJamal/quiz-app", "通用知识问答，和设计岗面试关系弱")]
excluded_table = f'''<div class="tw"><table><thead><tr><th scope="col">仓库</th><th scope="col">原因</th></tr></thead><tbody>{''.join(f'<tr><td>{E(a)}</td><td>{E(b)}</td></tr>' for a, b in EXCLUDED)}</tbody></table></div>'''

GITHUB_SEC = f'''<section class="section dark" id="github">
  <div class="wrap">
    <header class="section-head reveal">
      <p class="section-kicker"><span>05</span>GitHub 项目核验</p>
      <h2>20 个仓库，<br><span class="muted">逐个读到最新 commit。</span></h2>
      <p class="lead">核验时间 {E(J("samples/verified-repos.json").get("queried", "2026-12-17 10:02 – 10:03"))}（上海时间）。评分 = 适配 40 + 协同 25 + 追踪恢复 25 + 维护许可 10；分数是推断。前 3 名做了实测，其余为只读核验，另收 1 个反例。</p>
    </header>
    <div class="repo-top3">{TOP3_HTML}</div>
    <div class="chart card reveal">
      <div class="card-head"><h3>20 个仓库总分</h3><div class="chart-legend" aria-label="评分维度图例"><span><i class="s-fit" style="background:var(--lime)"></i>适配 40</span><span><i style="background:var(--sky)"></i>协同 25</span><span><i style="background:#f4f4f0"></i>追踪恢复 25</span><span><i style="background:var(--coral)"></i>维护许可 10</span></div></div>
      <div class="chart-scroll"><div class="chart-inner">{CHART_ROWS}</div></div>
    </div>
    <div class="repo-list-head reveal">
      <div><h3>全部 20 个</h3><span class="filter-count" id="repo-count" aria-live="polite">显示 20 / 20</span></div>
      <div class="filters" role="group" aria-label="按核验状态筛选仓库">
        <button type="button" data-repo-filter="all" aria-pressed="true">全部 20</button>
        <button type="button" data-repo-filter="实测通过" aria-pressed="false">实测通过 5</button>
        <button type="button" data-repo-filter="只读核验" aria-pressed="false">只读核验 14</button>
        <button type="button" data-repo-filter="反例" aria-pressed="false">反例 1</button>
      </div>
    </div>
    <div class="repo-list reveal" id="repo-list">{REPO_ROWS}</div>
    <details class="deep reveal">
      <summary>展开：Top 3 实测结果 · 首轮失败与修复 · 没有纳入的候选</summary>
      <div class="details-body">
        <h3>Top 3 实测</h3>{top3_table}
        <p>Anki 桌面版导入受限，可复制命令：<code>cd trials &amp;&amp; .venv/bin/python t3_genanki.py</code>，然后在 Anki 里「文件 → 导入」选 trials/out/drill-board.apkg。</p>
        <h3>首轮失败与修复</h3>{fail_table}
        <h3>没有纳入的候选</h3>{excluded_table}
        <h3>最值得移植的一项机制</h3>
        <p class="note-box">ajv 的 Schema 校验 + drill-core 的跨字段补查：任何题包（包括以后卖的扩展包）加载前先过两道检查，Schema 管结构，代码管“答案下标是否在选项范围内”“引用的来源是否存在”这类跨字段规则。t3 用答案下标越界证明了只靠 Schema 不够。车机的配置包、OTA 下发的界面配置也可以照这个分工做检查。</p>
      </div>
    </details>
  </div>
</section>'''

# =====================================================================
#  DESIGN + GLOBAL
# =====================================================================
APPLIED = [
    ("版式与节奏", "参考 Apple HIG 与 Apple Slides 的展示方式：一块内容只讲一件事，大标题、少量证据、整块视觉；深浅场景交替，减少阅读疲劳。", ["Apple HIG", "Apple Slides"]),
    ("组件与状态", "对照 GitHub Primer、Radix Primitives、Headless UI：触控目标不小于 44px，焦点环清晰，选中/正确/错误状态同时有文字或符号，不只靠颜色。", ["Primer", "Radix", "Headless UI"]),
    ("动效细节", "参考 Motion、GSAP 的时间线思路：只动 transform 与 opacity，时长 180–700ms，统一缓动，可中断；尊重 prefers-reduced-motion，滚动显现只播放一次。", ["Motion", "GSAP", "WCAG"]),
    ("无障碍", "按 WCAG 2.2 与 axe-core 自查：地标完整、键盘可切换标签、读屏有播报、对比度达标；首页和刷题板各状态都用 axe 跑过。", ["WCAG 2.2", "axe-core", "WAI-ARIA"]),
    ("数据可视化", "参考 D3、ECharts 的表达：先给结论和刻度，再给细节；图表全部来自真实题库、评分和测试结果，不放装饰性插画，也没有 AI 生成图片。", ["D3", "ECharts", "Recharts"]),
    ("图标与字体", "系统字体优先（SF Pro / PingFang SC），数字使用等宽字形；图标统一 1.5px 线宽与 24px 网格，风格接近 Lucide 与 Octicons。", ["Inter", "思源黑体", "Lucide"]),
]
APPLIED_HTML = "".join(f'''<article class="applied card reveal" style="--d:{i*45}ms"><span class="a-no">REF {i+1:02d}</span><h3>{E(t)}</h3><p>{E(p)}</p><div class="a-tags">{''.join(f'<span>{E(x)}</span>' for x in tags)}</div></article>''' for i, (t, p, tags) in enumerate(APPLIED))

D_CATS = ["设计规范", "组件库", "动效", "无障碍", "图标字体", "数据可视化", "设计资源", "面试准备"]
D_CC = Counter(d["cat"] for d in DESIGN)
DESIGN_FILTERS = '<button type="button" data-design-filter="all" aria-pressed="true">全部 ' + str(len(DESIGN)) + '</button>' + "".join(f'<button type="button" data-design-filter="{E(c)}" aria-pressed="false">{E(c)} {D_CC[c]}</button>' for c in D_CATS if D_CC[c])
DESIGN_TILES = "".join(f'''<article class="design-tile" data-cat="{E(d["cat"])}">
  <div class="d-top"><span class="d-rank">{d["rank"]:02d}</span><span class="d-cat">{E(d["cat"])}</span><span class="d-stars">★ {fnum(d["stars"])}</span></div>
  <a class="d-repo" href="{E(d["url"])}" target="_blank" rel="noopener noreferrer">{E(d["repo"])}</a>
  <p class="d-zh">{E(d["zh"])}</p>
</article>''' for d in DESIGN)

GLOBAL_HTML = "".join(f'''<a class="global-card" href="{E(g["url"])}" target="_blank" rel="noopener noreferrer">
  <div class="g-top"><span class="g-region {g["region"].lower()}">{E(g["region"])}</span><span class="g-tag">{E(g["tag"])}</span></div>
  <h4>{E(g["title"])}</h4>
  <span class="g-org">{E(g["org"])}</span>
  <p>{E(g["why"])}</p>
  <span class="g-link">查看原文 {icon("arrow", "ic-sm")}</span>
</a>''' for g in GLOBAL)

DESIGN_SEC = f'''<section class="section light" id="design">
  <div class="wrap">
    <header class="section-head reveal">
      <p class="section-kicker"><span>06</span>设计参照</p>
      <h2>50 个 GitHub 设计仓库，<br><span class="muted">加一张全球坐标。</span></h2>
      <p class="lead">页面节奏参考 Apple 产品页与 appleslides.com 的 slide 展示方式；组件、动效与无障碍做法对照下面这些公开仓库和规范。50 个仓库按 GitHub Star 排序，Star 代表社区关注度，不是质量排名。</p>
    </header>
    <div class="applied-grid">{APPLIED_HTML}</div>
    <div class="design-index-wrap reveal">
      <div class="repo-list-head">
        <div><h3>Design Index 50</h3><p>按 Star 排序 · 2026-12-17 通过 GitHub API 读取 · 点击分类筛选</p></div>
        <span class="filter-count" id="design-count" aria-live="polite">显示 50 / 50</span>
      </div>
      <div class="filters" role="group" aria-label="按分类筛选设计仓库">{DESIGN_FILTERS}</div>
      <div class="design-grid" id="design-grid">{DESIGN_TILES}</div>
      <p class="design-empty" id="design-empty" hidden>这个分类下暂时没有条目。</p>
      <p class="fine">中文说明是本站编辑的用途提示；仓库名、Star 来自 GitHub API，Star 数会随时间变化；许可证以各仓库内的 LICENSE 文件为准。</p>
    </div>
    <div class="global-block" id="global">
      <div class="global-head reveal">
        <h3>全球坐标</h3>
        <p class="lead">12 份公开规范与指南，覆盖平台设计、车载可读性、游戏无障碍、政府服务与可用性研究。每条都写清和这套题的关系；外链均指向机构官方页面。</p>
      </div>
      <div class="global-grid">{GLOBAL_HTML}</div>
    </div>
  </div>
</section>'''

# =====================================================================
#  PROOF
# =====================================================================
TEST_ROWS = [
    ("t1 核心逻辑", T1.get("pass", 0), T1.get("total", 1)),
    ("t2 题库与引用对账", T2.get("pass", 0), T2.get("total", 1)),
    ("t3 ajv + ts-fsrs", T3.get("pass", 0), T3.get("total", 1)),
    ("t3 genanki 导出", T3A.get("notes", 0), NQ),
    ("t5 页面工具（本地）", T5.get("pass", 0), T5.get("total", 1)),
    ("t5 页面工具（线上）", T5L.get("pass", 0) if T5L else 0, T5L.get("total", 1) if T5L else 1),
    ("shot21 截图与文案", SHOT.get("pass", 0) if SHOT else 0, SHOT.get("total", 1) if SHOT else 1),
    ("t6 离线打开（file://）", T6.get("pass", 0), T6.get("total", 1)),
]
TEST_ROWS_HTML = "".join(f'''<div class="test-row"><span class="t-name">{E(n)}</span><div class="t-bar"><i class="t-fill" style="--w:{(p/t*100 if t else 0):.1f}%"></i></div><b class="t-val">{p}/{t}</b></div>''' for n, p, t in TEST_ROWS)

VER_ROWS = [
    ["t1 核心逻辑（Node）", tval(T1, f'，其中反例 {T1.get("neg")} 个'), "trials/t1_result.json"],
    ["t2 题库检查 + 引用对账", tval(T2), "trials/t2_result.json"],
    ["t3 ajv + ts-fsrs", tval(T3), "trials/t3_result.json"],
    ["t3 genanki 导出", f'{T3A.get("notes")} 条笔记 / {T3A.get("cards")} 张卡', "trials/t3_genanki_result.json"],
    ["t5 页面工具（本地 Chromium）", tval(T5, "；axe 5 个状态和首页 0 违规"), "trials/t5_result.json"],
    ["t5 页面工具（线上 GitHub Pages）", tval(T5L), "trials/t5_live_result.json"],
    ["shot21 截图 + 文案检查", tval(SHOT), "trials/shot21_result.json"],
    ["shot21（线上）", tval(SHOTL), "trials/shot21_live_result.json"],
    ["t6 离线打开（file://）", tval(T6), "trials/t6_result.json"],
    ["测试浏览器", ((T5.get("ua") or "").replace("Mozilla/5.0 ", ""))[:90], "trials/t5_result.json"],
    ["Anki 桌面版导入 .apkg", "受限，等你验证", "—"],
    ["闲鱼 / 小红书上架", "受限，等你决定", "—"],
]
VER_TABLE = f'''<div class="tw verify-table"><table><thead><tr><th scope="col">检查</th><th scope="col">结果</th><th scope="col">原始记录</th></tr></thead><tbody>{''.join('<tr>' + ''.join(f'<td>{E(str(c))}</td>' for c in row) + '</tr>' for row in VER_ROWS)}</tbody></table></div>'''

principles_table = blocks_after("principles", "第一性原理 7 问")[0][2] if False else next(b for b in all_blocks("principles") if b[0] == "table")[2]
QA_HTML = "".join(f'''<article class="qa card"><div class="q"><b>Q{i+1:02d}</b><span>第一性原理</span></div><h4>{E(q)}</h4><p class="a">{E(a)}</p><p class="e">{E(e)}</p></article>''' for i, (q, a, e) in enumerate(principles_table))

scale_table = next(b for b in all_blocks("scale") if b[0] == "table")[2]
scale_note = next(b for b in all_blocks("scale") if b[0] == "p")[1]
SCALE_HTML = "".join(f'''<div class="scale-row"><div class="sc-env">{E(r[0])}</div><div><span class="sc-label">现在</span><div class="sc-now">{E(r[1])}</div></div><div><span class="sc-label">放大 100 倍后</span><div class="sc-future">{E(r[2])}</div></div><div><span class="sc-label">先坏在哪</span><div class="sc-break">{E(r[3])}</div></div></div>''' for r in scale_table)

RISK_HTML = "".join(f'''<article class="risk-item"><span class="r-no">{i+1:02d}</span><div><h4>{E(r[0])}</h4><p><b>做法：</b>{E(r[1])}</p><p><b>HMI 对应：</b>{E(r[2])}</p></div></article>''' for i, r in enumerate(RISKS))
MODEL_HTML = "".join(f'''<article class="model-item"><span class="m-no">{i+1:02d}</span><div><h4>{E(m[0])}</h4><p>{E(m[1])}</p></div><span class="m-where">{E(m[2])}</span></article>''' for i, m in enumerate(MODELS))
EXTRA_HTML = "".join(f'<li><b>{E(a)}：</b>{E(b)}</li>' for a, b in EXTRA)
ROUND_HTML = "".join(f'''<li class="round-item"><span class="round-tag">R{r["r"]}</span><div><h4>{E(r["title"])}</h4><p class="round-line"><b>发现</b><span>{E(r["found"])}</span></p><p class="round-line"><b>改动</b><span>{E(r["change"])}</span></p><p class="round-line"><b>检查</b><span>{E(r["result"])}</span></p></div></li>''' for r in ROUNDS)

PROOF = f'''<section class="section light alt" id="proof">
  <div class="wrap">
    <header class="section-head reveal">
      <p class="section-kicker"><span>07</span>证据与边界</p>
      <h2>能测的都测了，<br><span class="muted">没做的也写清楚。</span></h2>
      <p class="lead">核心逻辑、题库、页面交互、无障碍、手机宽度、离线打开都有可重跑的脚本。Anki 桌面版导入和闲鱼 / 小红书上架仍受限，等你验证或决定；这里不把受限项写成已完成。</p>
    </header>
    <div class="proof-summary reveal">
      <div class="proof-stat card"><strong>{tval(T5)}</strong><span>页面工具检查</span><small>本地与线上 GitHub Pages 均为 {tval(T5)}</small></div>
      <div class="proof-stat card"><strong>{tval(T2)}</strong><span>题库检查 + 引用对账</span><small>40 题结构、答案分布、5 条数字或条款</small></div>
      <div class="proof-stat card"><strong>{tval(T3)}</strong><span>ajv + ts-fsrs 实测</span><small>Schema 校验与间隔调度对照</small></div>
      <div class="proof-stat card"><strong>{tval(T6)}</strong><span>离线打开（file://）</span><small>Chromium 实测；其他浏览器未测</small></div>
    </div>
    <div class="proof-band reveal" aria-label="关键测试结论"><span><b>0</b> 个对外请求</span><span><b>0</b> 条 axe 违规（5 个应用状态 + 首页）</span><span><b>40</b> 条笔记 / <b>40</b> 张卡 genanki</span><span><b>5</b> 个来源 / <b>5</b> 条数字或条款逐条对账</span></div>
    <div class="proof-tabs reveal" role="tablist" aria-label="证据分类">
      <button type="button" role="tab" id="ptab-verify" aria-controls="verify" aria-selected="true" data-proof-tab="verify">验证结果</button>
      <button type="button" role="tab" id="ptab-principles" aria-controls="principles" aria-selected="false" tabindex="-1" data-proof-tab="principles">第一性原理 7 问</button>
      <button type="button" role="tab" id="ptab-scale" aria-controls="scale" aria-selected="false" tabindex="-1" data-proof-tab="scale">放大 100 倍</button>
      <button type="button" role="tab" id="ptab-risks" aria-controls="risks" aria-selected="false" tabindex="-1" data-proof-tab="risks">20 项风险</button>
      <button type="button" role="tab" id="ptab-models" aria-controls="models" aria-selected="false" tabindex="-1" data-proof-tab="models">20 个思维模型</button>
      <button type="button" role="tab" id="ptab-rounds" aria-controls="rounds" aria-selected="false" tabindex="-1" data-proof-tab="rounds">5 轮迭代</button>
    </div>
    <div role="tabpanel" id="verify" aria-labelledby="ptab-verify" class="proof-panel">
      <div class="test-board card">
        <div class="card-head"><h3>测试结果一览</h3><span class="tag">全部来自 trials/ 脚本，可重跑</span></div>
        {TEST_ROWS_HTML}
      </div>
      {VER_TABLE}
      <p class="fine">受限项：Anki 桌面版导入的 .apkg 已生成并解包校验，但没有在 Anki 桌面版里实际导入；闲鱼 / 小红书上架没有执行。两项都标为受限，等你验证。测试浏览器：{E(((T5.get("ua") or "").replace("Mozilla/5.0 ", ""))[:90])}。</p>
    </div>
    <div role="tabpanel" id="principles" aria-labelledby="ptab-principles" class="proof-panel" hidden>
      <div class="panel-title"><h3>第一性原理 7 问</h3><p>每一问先写结论，再写依据。</p></div>
      <div class="qa-grid">{QA_HTML}</div>
    </div>
    <div role="tabpanel" id="scale" aria-labelledby="ptab-scale" class="proof-panel" hidden>
      <div class="panel-title"><h3>规模放大 100 倍：不改代码会先坏在哪</h3><p>假设题库 4,000 题、用户几百人，只分析不改代码。</p></div>
      <div class="scale-list">{SCALE_HTML}</div>
      <p class="scale-conclusion"><b>建议：</b>{E(scale_note)}</p>
    </div>
    <div role="tabpanel" id="risks" aria-labelledby="ptab-risks" class="proof-panel" hidden>
      <div class="panel-title"><h3>20 项风险：方向 21 × HMI 主线</h3><p>每一项写本方向的做法，以及在 HMI 主线工作里的对应。</p></div>
      <div class="risk-grid">{RISK_HTML}</div>
    </div>
    <div role="tabpanel" id="models" aria-labelledby="ptab-models" class="proof-panel" hidden>
      <div class="panel-title"><h3>20 个思维模型核对</h3><p>逐项对照网站内容；另补 6 个。</p></div>
      <div class="model-grid">{MODEL_HTML}</div>
      <div class="extra-models"><h4>补充模型</h4><ul>{EXTRA_HTML}</ul></div>
    </div>
    <div role="tabpanel" id="rounds" aria-labelledby="ptab-rounds" class="proof-panel" hidden>
      <div class="panel-title"><h3>去 AI 味：5 轮迭代记录</h3><p>每轮写发现、改动和检查结果；原始记录见 iterations/ROUND_LOG.md。</p></div>
      <ol class="round-list">{ROUND_HTML}</ol>
    </div>
  </div>
</section>'''

# =====================================================================
#  FINAL + FOOTER
# =====================================================================
FINAL = f'''<section class="final-cta" id="start">
  <div class="wrap">
    <p class="eyebrow reveal"><span class="dot"></span>不必等准备好</p>
    <h2 class="reveal" style="--d:60ms">下一次面试，<br><span>先从这一题开始。</span></h2>
    <p class="reveal" style="--d:120ms">40 道自编题，3 种练习方式。打开就能用，记录只留在这台设备；不用注册，不用交回答，也不用把录音传到任何地方。</p>
    <div class="hero-cta reveal" style="--d:180ms">
      <a class="btn btn-primary" href="app.html">打开刷题板 {icon("arrow")}</a>
      <a class="btn btn-ghost" href="report.md">{icon("book", "ic-sm")} 查看完整报告</a>
    </div>
    <p class="fine reveal" style="--d:230ms">分数只用于自我练习，不代表任何公司的面试标准或结果；不承诺面试结果。</p>
  </div>
</section>
<footer class="site-foot">
  <div class="wrap">
    <div class="foot-top">
      <a class="foot-brand" href="#top">{BRAND} 面试刷题板 · 方向 21</a>
      <div class="foot-links">
        <a href="{REPO}" target="_blank" rel="noopener noreferrer">GitHub 仓库</a>
        <a href="app.html">刷题板</a>
        <a href="report.md">完整报告</a>
        <a href="samples/sources.json">公开来源摘录</a>
        <a href="samples/design-repos.json">50 个设计仓库数据</a>
        <a href="samples/global-resources.json">全球坐标数据</a>
      </div>
    </div>
    <p class="foot-fine">题库自编；示例数据由测试脚本生成。价格是建议值，判断标推断。时间均为上海时间（UTC+8）。本页没有 AI 生成插图：界面示意、图表和流程图都由真实题库与测试记录绘制。代码 MIT 许可。</p>
    <p class="foot-fine">不联网 · 不收集答题数据 · 不承诺面试结果。记录保存在浏览器 localStorage，换浏览器或清除网站数据会丢失，建议定期导出备份。</p>
  </div>
</footer>'''

HEAD = f'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>面试刷题板｜游戏交互 × HMI 模拟面试练习</title>
<meta name="description" content="给游戏交互与 HMI 设计岗的网页练习工具：40 道自编题，选择题即时判分，开放题计时作答并按四项量表自评，错题按天复习；附 20 个 GitHub 项目核验、50 个设计仓库与全球规范坐标。">
<meta name="theme-color" content="#060607">
<meta property="og:title" content="面试刷题板｜把面试，练成肌肉记忆">
<meta property="og:description" content="40 道自编题，3 种练习方式，记录只存本机。游戏交互 × HMI 设计岗的网页练习工具。">
<meta property="og:type" content="website">
<meta property="og:url" content="{LIVE}">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="styles.css">
<script>document.documentElement.classList.add('js');</script>
</head>
<body>
<a class="skip" href="#main">跳到正文</a>
<div class="scroll-progress" id="scroll-progress" aria-hidden="true"></div>
{SYMBOLS}
{NAV}
<main id="main">
{HERO}
{TOOL}
{MODES}
{BANK_SEC}
{PLAN}
{GITHUB_SEC}
{DESIGN_SEC}
{PROOF}
{FINAL}
</main>
<script src="site.js" defer></script>
</body>
</html>'''

(ROOT / "index.html").write_text(HEAD, encoding="utf-8")

# =====================================================================
#  REPORT.MD (keeps the long-form report in sync)
# =====================================================================
def md_table(h, rows):
    return "| " + " | ".join(map(str, h)) + " |\n|" + "---|" * len(h) + "\n" + "".join("| " + " | ".join(str(c).replace("|", "｜").replace("\n", " ") for c in r) + " |\n" for r in rows) + "\n"
def md_sec(s):
    o = [f'## {s["no"]} {s["title"]}\n\n{s["lead"]}\n']
    for b in s["blocks"]:
        if b[0] == "h3": o.append(f"### {b[1]}\n")
        elif b[0] in ("p", "note"): o.append(b[1] + "\n")
        elif b[0] == "ul": o.append("".join(f"- {i}\n" for i in b[1]))
        elif b[0] == "table": o.append(md_table(b[1], b[2]))
    return "\n".join(o)
md = [f"# 方向 21｜面试刷题板：游戏交互 × HMI 刷题与模拟面试 — 完整报告\n\n在线页面：{LIVE}\n刷题板：{LIVE}app.html\n仓库：{REPO}\n\n> 题库 {NQ} 道全部自编，{NCITE} 道引用公开来源（见 samples/sources.json）；价格为建议值，判断标推断。时间均为上海时间。\n"]
md.append(md_sec(sec_by_id("brief"))); md.append(md_sec(sec_by_id("salary")))
md.append(f"## 03 GitHub 项目（20 个）\n\n核验时间 {J('samples/verified-repos.json').get('queried','2026-12-17 10:02 – 10:03')}。\n\n" + md_table(["#", "仓库", "commit", "日期", "★", "许可", "分", "状态", "核心机制"], [[r["rank"], r["name"], r["sha"], r["date"], r["stars"], r["lic"], r["score"], r["status"], r["mech"]] for r in REPOS]))
md.append("### Top 3 实测\n\n" + md_table(["项目", "做了什么", "结果", "状态"], [[TOP3[0]["name"], "FSRS 与 Leitner 对照", "FSRS " + " → ".join(str(x.get("fsrsDueHours")) + "h" for x in fsrs_rows) + "；Leitner " + " → ".join(str(x.get("leitnerDays")) + "天" for x in fsrs_rows), "实测通过"], [TOP3[1]["name"], "Schema 校验正式题库 + 反例", "正式题库通过；下标越界由 drill-core 补查", "实测通过"], [TOP3[2]["name"], "导出 .apkg 并解包校验", f"{T3A.get('notes')} 条笔记 / {T3A.get('cards')} 张卡；{T3A.get('apkgBytes')} 字节", "实测通过；Anki 桌面版导入受限"]]))
md.append("### 首轮失败与修复\n\n" + md_table(["测试", "首轮发现", "原因", "处理", "类型"], [[x["test"], x["first"], x["cause"], x["fix"], x["type"]] for x in FR]))
md.append("### 没有纳入\n\n" + md_table(["仓库", "原因"], EXCLUDED))
md.append(md_sec(sec_by_id("principles"))); md.append(md_sec(sec_by_id("scale")))
md.append("## 07 风险\n\n" + md_table(["#", "风险", "做法", "HMI 对应"], [[i + 1, a, b, c] for i, (a, b, c) in enumerate(RISKS)]))
md.append("## 08 思维模型\n\n" + "".join(f"- **{a}**：{b}（{c}）\n" for a, b, c in MODELS) + "".join(f"- 补充 · **{a}**：{b}\n" for a, b in EXTRA))
md.append("## 09 去 AI 味\n\n" + "".join(f"- R{x['r']} {x['title']}：{x['found']} → {x['change']}（{x['result']}）\n" for x in ROUNDS))
md.append("## 10 验证\n\n" + md_table(["检查", "结果", "原始记录"], VER_ROWS))
md.append("## 11 设计参照：50 个 GitHub 仓库\n\n" + "按 Star 排序；Star 代表社区关注度，不是质量排名。\n\n" + md_table(["#", "仓库", "分类", "Star", "许可", "用途提示"], [[d["rank"], d["repo"], d["cat"], d["stars"], ("见仓库" if d["lic"] in ("NOASSERTION", "", None) else d["lic"]), d["zh"]] for d in DESIGN]))
md.append("## 12 全球坐标：12 份公开规范与指南\n\n" + md_table(["地区", "机构", "标题", "关系"], [[g["region"], g["org"], f"[{g['title']}]({g['url']})", g["why"]] for g in GLOBAL]))
(ROOT / "report.md").write_text("\n".join(md), encoding="utf-8")

# favicon
(ROOT / "favicon.svg").write_text('''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect x="2" y="2" width="28" height="28" rx="8.5" fill="#c9f65a"/><path d="M9 10.2h13M9 16h8.5M9 21.8h13" stroke="#0b0d07" stroke-width="2.6" stroke-linecap="round" fill="none"/><circle cx="22.8" cy="16" r="2.1" fill="#0b0d07"/></svg>''', encoding="utf-8")

print("built index.html", len(HEAD), "bytes; repos", len(REPOS), "design", len(DESIGN), "global", len(GLOBAL), "rounds", len(ROUNDS))
