/* app.js — 面试刷题板界面。数据只存 localStorage，不发网络请求。MIT */
(function () {
  'use strict';
  var C = window.DrillCore, B = window.DRILL_BANK;
  var KEY = 'interview-drill-board-v1';
  var L = 'ABCDEF';
  var byId = {}; B.questions.forEach(function (q) { byId[q.id] = q; });
  var catName = {}; B.categories.forEach(function (c) { catName[c.id] = c.name; });
  var srcOf = {}; B.sources.forEach(function (s) { srcOf[s.id] = s; });
  var $ = function (s, el) { return (el || document).querySelector(s); };
  var esc = function (s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); };
  var params = new URLSearchParams(location.search);
  var fixedSeed = params.get('seed') ? parseInt(params.get('seed'), 10) : null;
  function seed() { return fixedSeed != null ? fixedSeed : (Date.now() % 2147483647); }

  function load() {
    try { var s = JSON.parse(localStorage.getItem(KEY)); if (s && s.items && Array.isArray(s.log)) return s; } catch (e) {}
    return C.emptyState();
  }
  var state = load();
  function save() { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {} refreshBadge(); }
  function say(t) { var el = $('#sr-live'); el.textContent = ''; setTimeout(function () { el.textContent = t; }, 30); }

  /* ---------- tabs ---------- */
  var tabs = Array.prototype.slice.call(document.querySelectorAll('[role=tab]'));
  function showTab(tab) {
    tabs.forEach(function (t) {
      var on = t === tab; t.setAttribute('aria-selected', on); t.tabIndex = on ? 0 : -1;
      document.getElementById(t.getAttribute('aria-controls')).hidden = !on;
    });
    if (tab.id === 't-review') renderReview();
    if (tab.id === 't-data') renderStats();
  }
  tabs.forEach(function (t, i) {
    t.addEventListener('click', function () { showTab(t); });
    t.addEventListener('keydown', function (e) {
      var k = e.key, j = null;
      if (k === 'ArrowRight') j = (i + 1) % tabs.length; else if (k === 'ArrowLeft') j = (i - 1 + tabs.length) % tabs.length;
      else if (k === 'Home') j = 0; else if (k === 'End') j = tabs.length - 1;
      if (j != null) { e.preventDefault(); tabs[j].focus(); showTab(tabs[j]); }
    });
  });
  function refreshBadge() {
    var n = C.reviewList(state, B, Date.now()).length, b = $('#due-badge');
    b.hidden = !n; b.textContent = n; b.setAttribute('aria-label', n + ' 道到期');
  }

  /* ---------- timer helper ---------- */
  var tick = null;
  function stopTick() { if (tick) { clearInterval(tick); tick = null; } }
  function runTimer(t, el, onEnd) {
    stopTick(); var warned = false;
    function draw() {
      var now = Date.now(), rem = C.timerRemaining(t.v, now);
      el.textContent = C.fmt(rem);
      el.classList.toggle('low', rem <= 10000);
      if (!warned && rem <= 15000 && rem > 0 && t.v.duration > 20000) { warned = true; say('还剩 15 秒'); }
      if (rem <= 0) { stopTick(); say('时间到'); onEnd(); }
    }
    draw(); tick = setInterval(draw, 250);
  }

  /* ---------- 刷题 ---------- */
  var catSel = $('#d-cat'), mcat = $('#m-cat');
  B.categories.forEach(function (c) {
    catSel.insertAdjacentHTML('beforeend', '<option value="' + c.id + '">' + esc(c.name) + '</option>');
    if (B.questions.some(function (q) { return q.cat === c.id && q.type === 'open'; })) mcat.insertAdjacentHTML('beforeend', '<option value="' + c.id + '">' + esc(c.name) + '</option>');
  });
  function drillOpts() {
    var mode = $('input[name=dmode]:checked').value;
    var types = $('#d-open').checked ? ['single', 'multi', 'open'] : ['single', 'multi'];
    catSel.disabled = mode === 'random';
    var cat = mode === 'random' ? 'all' : catSel.value;
    return { mode: mode, types: types, category: cat, n: parseInt($('#d-n').value, 10) || 0 };
  }
  function updatePool() {
    var o = drillOpts(); var n = C.pick(B, { category: o.category, types: o.types }).length;
    $('#d-pool').textContent = '当前范围共 ' + n + ' 题' + (o.n && o.n < n ? '，本次抽 ' + o.n + ' 题' : '，本次全部练习') + '。';
  }
  $('#drill-setup').addEventListener('change', updatePool); updatePool();
  $('#drill-setup').addEventListener('submit', function (e) {
    e.preventDefault(); var o = drillOpts();
    var qs = C.pick(B, { category: o.category, types: o.types, n: o.n, seed: seed() });
    if (!qs.length) { say('这个范围没有题目'); return; }
    startDrill(qs, o.mode === 'timed', '刷题');
  });

  var run = null;
  function startDrill(qs, timed, label) {
    run = { qs: qs, i: 0, timed: timed, results: [], label: label, seed: seed() };
    $('#drill-setup').hidden = true; $('#drill-run').hidden = false;
    renderQ();
  }
  function order(q) {   // 选项显示顺序随机，避免记位置
    var idx = q.options.map(function (_, i) { return i; });
    var h = 0; for (var k = 0; k < q.id.length; k++) h = (h * 31 + q.id.charCodeAt(k)) >>> 0;
    return C.shuffle(idx, (run.seed ^ h) >>> 0);
  }
  function srcHTML(q) {
    if (!q.source) return '';
    var s = srcOf[q.source];
    return '<p class="src">出处：<a href="' + esc(s.url) + '" target="_blank" rel="noopener noreferrer">' + esc(s.title) + '</a></p>';
  }
  function rubricHTML(prefix) {
    return B.rubric.map(function (r) {
      return '<fieldset class="rub"><legend>' + esc(r.name) + '</legend>' + r.anchors.map(function (a, i) {
        return '<label><input type="radio" name="' + prefix + r.id + '" value="' + (i + 1) + '"> <span><b>' + (i + 1) + '</b>' + esc(a) + '</span></label>';
      }).join('') + '</fieldset>';
    }).join('');
  }
  function readRubric(prefix, el) {
    var out = {};
    B.rubric.forEach(function (r) { var c = el.querySelector('input[name="' + prefix + r.id + '"]:checked'); if (c) out[r.id] = parseInt(c.value, 10); });
    return out;
  }
  function renderQ() {
    stopTick();
    var q = run.qs[run.i], box = $('#drill-run');
    var head = '<div class="card"><div class="meta"><span>' + esc(run.label) + ' · 第 ' + (run.i + 1) + ' / ' + run.qs.length + ' 题 · ' + esc(catName[q.cat]) + ' · ' + (q.type === 'single' ? '单选' : q.type === 'multi' ? '多选' : '开放题') + '</span>' +
      (run.timed && q.type !== 'open' ? '<span>剩余 <span class="timer" role="timer" id="d-timer">1:00</span></span>' : '') + '</div>' +
      '<h2 class="stem" id="d-stem" tabindex="-1">' + esc(q.stem) + '</h2>';
    run.t0 = Date.now();
    if (q.type === 'open') {
      box.innerHTML = head + '<p class="hint">开放题：先写下你会讲的要点（或出声讲一遍），再按量表自评，然后对照参考要点。</p>' +
        '<label for="d-note" class="sr-only">要点笔记</label><textarea id="d-note" placeholder="要点笔记，只保存在本机"></textarea>' +
        '<h3>自评</h3>' + rubricHTML('dr-') + '<p id="d-err" class="hint" role="alert"></p>' +
        '<button type="button" class="btn primary" id="d-submit">提交自评</button> <button type="button" class="btn" id="d-quit">结束练习</button><div id="d-fb"></div></div>';
      $('#d-submit').onclick = function () {
        var rt = readRubric('dr-', box), sc = C.rubricScore(B.rubric, rt);
        if (!sc) { $('#d-err').textContent = '四项都要选一个分数。'; return; }
        finishQ(q, { correct: sc.pass, score: Math.round(sc.avg / 4 * 100) / 100, ratings: rt, note: $('#d-note').value },
          '自评均分 ' + sc.avg + ' / 4（' + sc.level + '）' + (sc.pass ? '，记为过关。' : '，低于 2.5，加入错题本。'), pointsHTML(q));
      };
    } else {
      var ord = order(q), multi = q.type === 'multi';
      box.innerHTML = head + '<fieldset class="opts" id="d-opts"><legend class="sr-only">选项' + (multi ? '（多选）' : '') + '</legend>' +
        ord.map(function (oi, di) {
          return '<label data-oi="' + oi + '"><input type="' + (multi ? 'checkbox' : 'radio') + '" name="d-opt" value="' + oi + '"> <span>' + L[di] + '. ' + esc(q.options[oi]) + '</span><span class="mark"></span></label>';
        }).join('') + '</fieldset>' +
        '<button type="button" class="btn primary" id="d-submit">提交</button> <button type="button" class="btn" id="d-quit">结束练习</button><div id="d-fb"></div></div>';
      $('#d-submit').onclick = function () { submitChoice(q); };
      if (run.timed) { run.timer = { v: C.timerStart(60000, Date.now()) }; runTimer(run.timer, $('#d-timer'), function () { submitChoice(q, true); }); }
    }
    $('#d-quit').onclick = function () { stopTick(); showResult(); };
    $('#d-stem').focus();
  }
  function pointsHTML(q) {
    return '<p><strong>参考要点</strong></p><ul class="points">' + q.points.map(function (p) { return '<li>' + esc(p) + '</li>'; }).join('') + '</ul><p>' + esc(q.explain) + '</p>' + srcHTML(q);
  }
  function submitChoice(q, timeout) {
    stopTick();
    var picked = Array.prototype.map.call(document.querySelectorAll('#d-opts input:checked'), function (x) { return parseInt(x.value, 10); });
    if (!picked.length && !timeout) { say('请先选择答案'); return; }
    var g = C.gradeChoice(q, q.type === 'single' ? (picked.length ? picked[0] : -1) : picked);
    var right = q.type === 'single' ? [q.answer] : q.answers;
    Array.prototype.forEach.call(document.querySelectorAll('#d-opts label'), function (lb) {
      var oi = parseInt(lb.getAttribute('data-oi'), 10), isR = right.indexOf(oi) >= 0, isP = picked.indexOf(oi) >= 0;
      lb.querySelector('input').disabled = true;
      if (isR) { lb.classList.add('right'); lb.querySelector('.mark').textContent = q.type === 'multi' ? (isP ? '✓ 正确答案（你选了）' : '✓ 正确答案（你漏选了）') : '✓ 正确答案'; }
      else if (isP) { lb.classList.add('wrong'); lb.querySelector('.mark').textContent = '✗ 你的选择'; }
    });
    var hit = picked.filter(function (x) { return right.indexOf(x) >= 0; }).length, extra = picked.length - hit, miss = right.length - hit;
    var why = q.type === 'multi' && !g.correct ? '（选对 ' + hit + ' 项，漏选 ' + miss + ' 项，错选 ' + extra + ' 项）' : '';
    var msg = (timeout ? '时间到。' : '') + (g.correct ? '回答正确。' : g.score > 0 ? '部分正确，得分 ' + g.score + why + '。' : '回答错误' + why + '。');
    finishQ(q, { correct: g.correct, score: g.score, picked: picked }, msg, '<p>' + esc(q.explain) + '</p>' + srcHTML(q));
  }
  function finishQ(q, r, msg, detail) {
    r.ms = Date.now() - run.t0;
    state = C.applyAttempt(state, q, r, Date.now()); save();
    run.results.push({ id: q.id, correct: r.correct, score: r.score });
    var last = run.i === run.qs.length - 1;
    $('#d-submit').disabled = true;
    $('#d-fb').innerHTML = '<div class="fb" role="status"><p><strong>' + esc(msg) + '</strong></p>' + detail + '</div>' +
      '<button type="button" class="btn primary" id="d-next">' + (last ? '查看结果' : '下一题') + '</button>';
    $('#d-next').onclick = function () { if (last) showResult(); else { run.i++; renderQ(); } };
    $('#d-next').focus();
  }
  function showResult() {
    var s = C.summarize(run.results), per = {};
    run.results.forEach(function (r) { var c = byId[r.id].cat; per[c] = per[c] || { n: 0, sc: 0 }; per[c].n++; per[c].sc += r.score; });
    var wrong = run.results.filter(function (r) { return !r.correct; });
    $('#drill-run').innerHTML = '<div class="card" id="d-result"><h2 tabindex="-1" id="d-rh">本次结果</h2>' +
      '<p><span class="score">' + s.pct + '%</span> 共 ' + s.n + ' 题，完全答对 ' + s.correct + ' 题，得分 ' + s.score + '。</p>' +
      (s.n ? '<table><caption class="sr-only">分类得分</caption><thead><tr><th scope="col">分类</th><th scope="col">题数</th><th scope="col">得分率</th></tr></thead><tbody>' +
      Object.keys(per).map(function (c) { return '<tr><td>' + esc(catName[c]) + '</td><td>' + per[c].n + '</td><td>' + Math.round(per[c].sc / per[c].n * 1000) / 10 + '%</td></tr>'; }).join('') + '</tbody></table>' : '') +
      (wrong.length ? '<h3>没答对的题（已进错题本）</h3><ul>' + wrong.map(function (r) { return '<li>' + esc(r.id) + '：' + esc(byId[r.id].stem) + '</li>'; }).join('') + '</ul>' : '<p>这一轮没有错题。</p>') +
      '<button type="button" class="btn primary" id="d-again">再练一轮</button> <button type="button" class="btn" id="d-toreview">去错题本</button></div>';
    $('#d-again').onclick = function () { $('#drill-run').hidden = true; $('#drill-setup').hidden = false; updatePool(); $('#drill-setup button[type=submit]').focus(); };
    $('#d-toreview').onclick = function () { showTab($('#t-review')); $('#t-review').focus(); };
    $('#d-rh').focus();
  }

  /* ---------- 模拟面试 ---------- */
  var mock = null;
  $('#mock-setup').addEventListener('submit', function (e) {
    e.preventDefault();
    var qs = C.pick(B, { types: ['open'], category: mcat.value, n: parseInt($('#m-n').value, 10) || 0, seed: seed() });
    mock = { qs: qs, i: 0, res: [], startedAt: Date.now() };
    $('#mock-setup').hidden = true; $('#mock-run').hidden = false; mockPrep();
  });
  function mockHead(q, phase) {
    return '<div class="card"><div class="meta"><span>模拟面试 · 第 ' + (mock.i + 1) + ' / ' + mock.qs.length + ' 题 · ' + esc(catName[q.cat]) + ' · ' + phase + '</span></div>' +
      '<h2 class="stem" id="m-stem" tabindex="-1">' + esc(q.stem) + '</h2>';
  }
  function mockPrep() {
    var q = mock.qs[mock.i];
    $('#mock-run').innerHTML = mockHead(q, '准备') + '<p>准备时间</p><p class="big" role="timer" id="m-timer">0:30</p>' +
      '<button type="button" class="btn primary" id="m-go">准备好了，开始作答</button></div>';
    var t = { v: C.timerStart(q.prepSec * 1000, Date.now()) };
    runTimer(t, $('#m-timer'), mockAnswer);
    $('#m-go').onclick = function () { stopTick(); mockAnswer(); };
    $('#m-stem').focus();
  }
  function mockAnswer() {
    var q = mock.qs[mock.i];
    $('#mock-run').innerHTML = mockHead(q, '作答') + '<p>作答时间（' + q.timeSec + ' 秒）</p><p class="big" role="timer" id="m-timer">' + C.fmt(q.timeSec * 1000) + '</p>' +
      '<label for="m-note" class="sr-only">笔记</label><textarea id="m-note" placeholder="可以不写，建议出声回答。笔记只保存在本机。"></textarea>' +
      '<button type="button" class="btn" id="m-pause">暂停</button> <button type="button" class="btn primary" id="m-done">答完了</button></div>';
    var t = { v: C.timerStart(q.timeSec * 1000, Date.now()) }; mock.t = t; mock.t0 = Date.now();
    var end = function () { stopTick(); mock.used = C.timerElapsed(t.v, Date.now()); mockRate(); };
    runTimer(t, $('#m-timer'), end);
    $('#m-pause').onclick = function () {
      var b = $('#m-pause');
      if (t.v.pausedAt == null) { t.v = C.timerPause(t.v, Date.now()); stopTick(); b.textContent = '继续'; say('已暂停'); }
      else { t.v = C.timerResume(t.v, Date.now()); b.textContent = '暂停'; runTimer(t, $('#m-timer'), end); }
    };
    $('#m-done').onclick = end;
    $('#m-stem').focus();
  }
  function mockRate() {
    var q = mock.qs[mock.i], note = ($('#m-note') || {}).value || '';
    mock.note = note;
    $('#mock-run').innerHTML = mockHead(q, '自评') + '<p>用时 ' + C.fmtElapsed(mock.used) + '。对照下面四项，选最接近你刚才回答的一档。</p>' + rubricHTML('mk-') +
      '<p id="m-err" class="hint" role="alert"></p><button type="button" class="btn primary" id="m-save">保存自评并看参考要点</button><div id="m-fb"></div></div>';
    $('#m-save').onclick = function () {
      var rt = readRubric('mk-', $('#mock-run')), sc = C.rubricScore(B.rubric, rt);
      if (!sc) { $('#m-err').textContent = '四项都要选一个分数。'; return; }
      state = C.applyAttempt(state, q, { correct: sc.pass, score: Math.round(sc.avg / 4 * 100) / 100, ratings: rt, note: mock.note, ms: mock.used }, Date.now()); save();
      mock.res.push({ id: q.id, sc: sc, rt: rt, ms: mock.used });
      var last = mock.i === mock.qs.length - 1;
      $('#m-save').disabled = true;
      $('#m-fb').innerHTML = '<div class="fb" role="status"><p><strong>自评均分 ' + sc.avg + ' / 4（' + sc.level + '）</strong></p>' + pointsHTML(q) + '</div>' +
        '<button type="button" class="btn primary" id="m-next">' + (last ? '查看面试小结' : '下一题') + '</button>';
      $('#m-next').onclick = function () { if (last) mockSummary(); else { mock.i++; mockPrep(); } };
      $('#m-next').focus();
    };
  }
  function mockSummary() {
    var dims = B.rubric.map(function (r) {
      var sum = 0; mock.res.forEach(function (x) { sum += x.rt[r.id]; });
      return { name: r.name, avg: Math.round(sum / mock.res.length * 100) / 100 };
    });
    var weak = dims.slice().sort(function (a, b) { return a.avg - b.avg; })[0];
    var total = 0; mock.res.forEach(function (x) { total += x.ms; });
    state.sessions.push({ at: Date.now(), n: mock.res.length, dims: dims, ms: total }); save();
    $('#mock-run').innerHTML = '<div class="card"><h2 id="m-sh" tabindex="-1">面试小结</h2><p>共 ' + mock.res.length + ' 题，总作答时间 ' + C.fmtElapsed(total) + '。</p>' +
      '<table><caption class="sr-only">各维度自评均分</caption><thead><tr><th scope="col">维度</th><th scope="col">均分（满分 4）</th></tr></thead><tbody>' +
      dims.map(function (d) { return '<tr><td>' + esc(d.name) + '</td><td>' + d.avg + '</td></tr>'; }).join('') + '</tbody></table>' +
      '<p>最需要加强：<strong>' + esc(weak.name) + '</strong>。下一轮可以专门盯这一项。</p>' +
      '<table><caption class="sr-only">逐题结果</caption><thead><tr><th scope="col">题号</th><th scope="col">用时</th><th scope="col">均分</th><th scope="col">等级</th></tr></thead><tbody>' +
      mock.res.map(function (x) { return '<tr><td>' + x.id + '</td><td>' + C.fmtElapsed(x.ms) + '</td><td>' + x.sc.avg + '</td><td>' + x.sc.level + '</td></tr>'; }).join('') + '</tbody></table>' +
      '<p class="hint">自评分只反映你对自己回答的判断，适合用来比较前后几轮，不代表真实面试结果。</p>' +
      '<button type="button" class="btn primary" id="m-again">再来一轮</button></div>';
    $('#m-again').onclick = function () { $('#mock-run').hidden = true; $('#mock-setup').hidden = false; $('#mock-setup button[type=submit]').focus(); };
    $('#m-sh').focus();
  }

  /* ---------- 错题本 ---------- */
  function day(ms) { return C.iso(ms).slice(5, 10); }
  function renderReview() {
    var now = Date.now(), due = C.reviewList(state, B, now), all = C.wrongIds(state).filter(function (id) { return byId[id]; });
    $('#rv-summary').textContent = '到期 ' + due.length + ' 道，错过的题共 ' + all.length + ' 道。';
    $('#rv-start').disabled = !due.length;
    $('#rv-list').innerHTML = all.length ? '<table><caption class="sr-only">错题列表</caption><thead><tr><th scope="col">题号</th><th scope="col">题目</th><th scope="col">盒子</th><th scope="col">下次复习</th></tr></thead><tbody>' +
      all.map(function (id) { var it = state.items[id]; return '<tr><td>' + id + '</td><td>' + esc(byId[id].stem.slice(0, 40)) + (byId[id].stem.length > 40 ? '…' : '') + '</td><td>' + it.box + (it.box >= 5 ? '（已掌握）' : '') + '</td><td>' + (it.due <= now ? '今天' : day(it.due)) + '</td></tr>'; }).join('') + '</tbody></table>' : '<p>还没有错题。</p>';
  }
  $('#rv-start').addEventListener('click', function () {
    var due = C.reviewList(state, B, Date.now()); if (!due.length) return;
    showTab($('#t-drill'));
    startDrill(due.map(function (id) { return byId[id]; }), false, '错题复习');
  });

  /* ---------- 记录与导出 ---------- */
  function renderStats() {
    var st = C.stats(state, B);
    $('#st-table').innerHTML = '<p>共作答 ' + state.log.length + ' 次，模拟面试 ' + state.sessions.length + ' 轮。</p><table><caption class="sr-only">分类统计</caption><thead><tr><th scope="col">分类</th><th scope="col">作答次数</th><th scope="col">完全答对率</th><th scope="col">开放题自评均分</th></tr></thead><tbody>' +
      Object.keys(st).map(function (k) { var c = st[k]; return '<tr><td>' + esc(c.name) + '</td><td>' + c.attempts + '</td><td>' + (c.rate == null ? '—' : c.rate + '%') + '</td><td>' + (c.rubricAvg == null ? '—' : c.rubricAvg + ' / 4') + '</td></tr>'; }).join('') + '</tbody></table>';
  }
  function download(name, text, type) {
    var a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([text], { type: type }));
    a.download = name; a.textContent = name; document.body.appendChild(a); a.click(); a.remove();
    setTimeout(function () { URL.revokeObjectURL(a.href); }, 1000);
  }
  function stamp() { return C.iso(Date.now()).slice(0, 10); }
  $('#ex-csv').onclick = function () { download('drill-log-' + stamp() + '.csv', C.toCSV(state, B), 'text/csv;charset=utf-8'); };
  $('#ex-md').onclick = function () { download('drill-review-' + stamp() + '.md', C.toMarkdown(state, B, Date.now()), 'text/markdown;charset=utf-8'); };
  $('#ex-json').onclick = function () { download('drill-backup-' + stamp() + '.json', C.backup(state, Date.now()), 'application/json'); };
  $('#im-file').addEventListener('change', function (e) {
    var f = e.target.files[0]; if (!f) return;
    var rd = new FileReader();
    rd.onload = function () {
      var r = C.restore(String(rd.result), B), msg = $('#im-msg');
      if (!r.ok) { msg.textContent = '没有导入：' + r.error + '。现有记录未改动。'; return; }
      state = r.state; save(); renderStats();
      msg.textContent = '已导入 ' + state.log.length + ' 条作答记录。';
    };
    rd.readAsText(f); e.target.value = '';
  });
  $('#clear').onclick = function () {
    if (!window.confirm('确定清空这台设备上的全部练习记录？建议先导出备份。')) return;
    state = C.emptyState(); save(); renderStats(); $('#im-msg').textContent = '记录已清空。';
  };

  refreshBadge();
  window.__drill = { get state() { return state; } };
})();


