/* drill-core.js — 刷题 + 模拟面试的纯函数逻辑，无网络、无 DOM。MIT */
(function (root, factory) {
  var api = factory();
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.DrillCore = api;
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  var DAY = 86400000;
  var INTERVALS = [0, 1, 3, 7, 14];           // Leitner 1–5 盒的复习间隔（天），建议值
  var OPEN_PASS = 2.5;                         // 开放题自评平均分 ≥ 2.5 记为“过关”，建议值
  var TYPES = ['single', 'multi', 'open'];

  function mulberry32(seed) {
    var a = seed >>> 0;
    return function () {
      a = (a + 0x6D2B79F5) >>> 0;
      var t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function shuffle(arr, seed) {
    var out = arr.slice(), rnd = mulberry32(seed);
    for (var i = out.length - 1; i > 0; i--) {
      var j = Math.floor(rnd() * (i + 1));
      var t = out[i]; out[i] = out[j]; out[j] = t;
    }
    return out;
  }
  function norm(s) { return String(s || '').replace(/[\s，。？?！!、：:“”"（）()]/g, '').toLowerCase(); }

  function validateBank(bank) {
    var errs = [];
    if (!bank || !Array.isArray(bank.questions)) return ['questions 不是数组'];
    var cats = {}; (bank.categories || []).forEach(function (c) { cats[c.id] = 1; });
    var srcs = {}; (bank.sources || []).forEach(function (s) {
      if (!/^https:\/\//.test(s.url || '')) errs.push('来源 ' + s.id + ' 的 url 不是 https');
      srcs[s.id] = 1;
    });
    var ids = {}, stems = {};
    bank.questions.forEach(function (q, k) {
      var tag = q.id || ('#' + k);
      if (!q.id) errs.push(tag + ' 缺 id');
      else if (ids[q.id]) errs.push(tag + ' id 重复'); else ids[q.id] = 1;
      var n = norm(q.stem);
      if (!n) errs.push(tag + ' 缺题干');
      else if (stems[n]) errs.push(tag + ' 题干与 ' + stems[n] + ' 重复'); else stems[n] = tag;
      if (!cats[q.cat]) errs.push(tag + ' 分类不存在: ' + q.cat);
      if (TYPES.indexOf(q.type) < 0) errs.push(tag + ' 题型无效: ' + q.type);
      if (!q.explain || String(q.explain).length < 8) errs.push(tag + ' 缺解析');
      if (q.source && !srcs[q.source]) errs.push(tag + ' 引用了不存在的来源 ' + q.source);
      if (q.type === 'single' || q.type === 'multi') {
        var len = Array.isArray(q.options) ? q.options.length : 0;
        if (len < 2 || len > 6) errs.push(tag + ' 选项数应为 2–6');
        if (q.type === 'single' && !(Number.isInteger(q.answer) && q.answer >= 0 && q.answer < len)) errs.push(tag + ' 答案下标越界');
        if (q.type === 'multi') {
          var a = q.answers;
          if (!Array.isArray(a) || a.length < 2) errs.push(tag + ' 多选题至少 2 个正确项');
          else {
            var seen = {};
            a.forEach(function (x) {
              if (!(Number.isInteger(x) && x >= 0 && x < len)) errs.push(tag + ' 答案下标越界');
              if (seen[x]) errs.push(tag + ' 答案重复'); seen[x] = 1;
            });
            if (a.length === len) errs.push(tag + ' 多选题不能全选都对');
          }
        }
      }
      if (q.type === 'open') {
        if (!Array.isArray(q.points) || q.points.length < 2) errs.push(tag + ' 开放题至少 2 个要点');
        if (!(q.timeSec >= 30 && q.timeSec <= 600)) errs.push(tag + ' 作答时长应在 30–600 秒');
      }
    });
    return errs;
  }

  function pick(bank, opt) {
    opt = opt || {};
    var pool = bank.questions.filter(function (q) {
      if (opt.category && opt.category !== 'all' && q.cat !== opt.category) return false;
      if (opt.types && opt.types.indexOf(q.type) < 0) return false;
      if (opt.ids && opt.ids.indexOf(q.id) < 0) return false;
      return true;
    });
    var seed = opt.seed == null ? 1 : opt.seed;
    var list = opt.mode === 'ordered' ? pool : shuffle(pool, seed);
    return list.slice(0, opt.n || list.length);
  }

  // 单选：对/错。多选：完全一致才算对；部分分 = max(0, (选对数 - 选错数) / 正确项数)
  function gradeChoice(q, picked) {
    if (q.type === 'single') {
      var ok = picked === q.answer || (Array.isArray(picked) && picked.length === 1 && picked[0] === q.answer);
      return { correct: ok, score: ok ? 1 : 0 };
    }
    if (q.type === 'multi') {
      var p = Array.isArray(picked) ? picked : [];
      var uniq = p.filter(function (x, i) { return p.indexOf(x) === i; });
      var hit = 0, wrong = 0;
      uniq.forEach(function (x) { if (q.answers.indexOf(x) >= 0) hit++; else wrong++; });
      var exact = hit === q.answers.length && wrong === 0;
      var sc = Math.max(0, (hit - wrong) / q.answers.length);
      return { correct: exact, score: Math.round(sc * 100) / 100 };
    }
    throw new Error('gradeChoice 只处理选择题');
  }

  function rubricScore(rubric, ratings) {
    if (!ratings) return null;
    var sum = 0;
    for (var i = 0; i < rubric.length; i++) {
      var v = ratings[rubric[i].id];
      if (!(Number.isInteger(v) && v >= 1 && v <= 4)) return null;
      sum += v;
    }
    var avg = Math.round(sum / rubric.length * 100) / 100;
    var level = avg >= 3 ? '好' : avg >= 2 ? '合格' : '待加强';
    return { total: sum, max: rubric.length * 4, avg: avg, level: level, pass: avg >= OPEN_PASS };
  }

  function nextBox(box, ok) { box = box || 1; return ok ? Math.min(box + 1, 5) : 1; }
  function dueAt(now, box) { return now + INTERVALS[(box || 1) - 1] * DAY; }

  function emptyState() { return { v: 1, items: {}, log: [], sessions: [] }; }

  // result: {score:0..1, correct:bool, ms, picked?, ratings?, note?}
  function applyAttempt(state, q, result, now) {
    var st = state || emptyState();
    var it = st.items[q.id] || { box: 0, due: 0, attempts: 0, wrong: 0, lastScore: null };
    var ok = !!result.correct;
    var box = it.box === 0 ? (ok ? 2 : 1) : nextBox(it.box, ok);
    st.items[q.id] = {
      box: box, due: dueAt(now, box), attempts: it.attempts + 1,
      wrong: it.wrong + (ok ? 0 : 1), lastScore: result.score, lastAt: now
    };
    var entry = { qid: q.id, at: now, score: result.score, correct: ok, ms: result.ms || 0 };
    if (result.ratings) entry.ratings = result.ratings;
    if (result.note) entry.note = String(result.note).slice(0, 2000);
    st.log.push(entry);
    return st;
  }

  function reviewList(state, bank, now) {
    var byId = {}; bank.questions.forEach(function (q) { byId[q.id] = q; });
    return Object.keys(state.items).filter(function (id) {
      var it = state.items[id];
      return byId[id] && it.wrong > 0 && it.box < 5 && it.due <= now;
    }).sort(function (a, b) {
      var x = state.items[a], y = state.items[b];
      return x.box - y.box || x.due - y.due || (a < b ? -1 : 1);
    });
  }
  function wrongIds(state) {
    return Object.keys(state.items).filter(function (id) { return state.items[id].wrong > 0; }).sort();
  }

  function stats(state, bank) {
    var catOf = {}; bank.questions.forEach(function (q) { catOf[q.id] = q.cat; });
    var out = {};
    bank.categories.forEach(function (c) { out[c.id] = { name: c.name, attempts: 0, correct: 0, scoreSum: 0, rubricN: 0, rubricSum: 0 }; });
    state.log.forEach(function (e) {
      var c = out[catOf[e.qid]]; if (!c) return;
      c.attempts++; if (e.correct) c.correct++; c.scoreSum += e.score;
      if (e.ratings) {
        var r = rubricScore(bank.rubric, e.ratings);
        if (r) { c.rubricN++; c.rubricSum += r.avg; }
      }
    });
    Object.keys(out).forEach(function (k) {
      var c = out[k];
      c.rate = c.attempts ? Math.round(c.correct / c.attempts * 1000) / 10 : null;
      c.rubricAvg = c.rubricN ? Math.round(c.rubricSum / c.rubricN * 100) / 100 : null;
    });
    return out;
  }

  function summarize(results) {   // 一次练习的结果页
    var n = results.length, correct = 0, score = 0;
    results.forEach(function (r) { if (r.correct) correct++; score += r.score; });
    return { n: n, correct: correct, score: Math.round(score * 100) / 100, pct: n ? Math.round(score / n * 1000) / 10 : 0 };
  }

  // 计时：纯函数，传入 now
  function timerStart(durationMs, now) { return { duration: durationMs, startedAt: now, pausedAt: null, pausedTotal: 0 }; }
  function timerPause(t, now) { return t.pausedAt != null ? t : Object.assign({}, t, { pausedAt: now }); }
  function timerResume(t, now) { return t.pausedAt == null ? t : Object.assign({}, t, { pausedAt: null, pausedTotal: t.pausedTotal + (now - t.pausedAt) }); }
  function timerElapsed(t, now) { var end = t.pausedAt != null ? t.pausedAt : now; return Math.max(0, end - t.startedAt - t.pausedTotal); }
  function timerRemaining(t, now) { return Math.max(0, t.duration - timerElapsed(t, now)); }
  function mmss(s) { return Math.floor(s / 60) + ':' + ('0' + (s % 60)).slice(-2); }
  function fmt(ms) { return mmss(Math.ceil(ms / 1000)); }          // 倒计时：向上取整，最后一秒显示 0:01
  function fmtElapsed(ms) { return mmss(Math.floor(ms / 1000)); }  // 已用时间：向下取整

  function csvCell(v) {
    var s = v == null ? '' : String(v);
    if (/^[=+\-@\t\r]/.test(s)) s = "'" + s;
    if (/[",\n\r]/.test(s)) s = '"' + s.replace(/"/g, '""') + '"';
    return s;
  }
  function iso(ms) {   // 上海时间
    var d = new Date(ms + 8 * 3600000);
    return d.toISOString().slice(0, 19).replace('T', ' ') + ' (UTC+8)';
  }
  function toCSV(state, bank) {
    var byId = {}; bank.questions.forEach(function (q) { byId[q.id] = q; });
    var dims = bank.rubric.map(function (r) { return r.id; });
    var head = ['时间', '题号', '分类', '题型', '得分', '是否正确', '用时(秒)'].concat(bank.rubric.map(function (r) { return '自评-' + r.name; })).concat(['笔记']);
    var rows = [head.map(csvCell).join(',')];
    state.log.forEach(function (e) {
      var q = byId[e.qid] || {};
      var row = [iso(e.at), e.qid, q.cat || '', q.type || '', e.score, e.correct ? '是' : '否', Math.round((e.ms || 0) / 1000)];
      dims.forEach(function (d) { row.push(e.ratings ? e.ratings[d] : ''); });
      row.push(e.note || '');
      rows.push(row.map(csvCell).join(','));
    });
    return '\uFEFF' + rows.join('\r\n') + '\r\n';
  }
  function toMarkdown(state, bank, now) {
    var st = stats(state, bank), lines = ['# 练习记录', '', '导出时间：' + iso(now), '', '| 分类 | 作答次数 | 正确率 | 开放题自评均分 |', '|---|---|---|---|'];
    Object.keys(st).forEach(function (k) {
      var c = st[k];
      lines.push('| ' + c.name + ' | ' + c.attempts + ' | ' + (c.rate == null ? '—' : c.rate + '%') + ' | ' + (c.rubricAvg == null ? '—' : c.rubricAvg + ' / 4') + ' |');
    });
    var w = wrongIds(state);
    lines.push('', '## 错题（' + w.length + '）', '');
    var byId = {}; bank.questions.forEach(function (q) { byId[q.id] = q; });
    w.forEach(function (id) { if (byId[id]) lines.push('- ' + id + '：' + byId[id].stem.replace(/\|/g, '｜')); });
    return lines.join('\n') + '\n';
  }
  function backup(state, now) { return JSON.stringify({ app: 'interview-drill-board', v: 1, exportedAt: iso(now), state: state }, null, 1); }
  function restore(text, bank) {
    var o;
    try { o = JSON.parse(text); } catch (e) { return { ok: false, error: '不是有效的 JSON' }; }
    if (!o || o.app !== 'interview-drill-board' || o.v !== 1) return { ok: false, error: '不是本工具导出的备份文件' };
    var s = o.state;
    if (!s || typeof s.items !== 'object' || !Array.isArray(s.log)) return { ok: false, error: '备份内容缺少 items 或 log' };
    var ids = {}; bank.questions.forEach(function (q) { ids[q.id] = 1; });
    for (var i = 0; i < s.log.length; i++) {
      var e = s.log[i];
      if (!e || !ids[e.qid] || typeof e.at !== 'number' || typeof e.score !== 'number' || e.score < 0 || e.score > 1) return { ok: false, error: '第 ' + (i + 1) + ' 条记录格式不对' };
    }
    for (var k in s.items) {
      var it = s.items[k];
      if (!ids[k] || !(it.box >= 1 && it.box <= 5)) return { ok: false, error: '题目状态 ' + k + ' 格式不对' };
    }
    if (!Array.isArray(s.sessions)) s.sessions = [];
    return { ok: true, state: s };
  }

  return {
    INTERVALS: INTERVALS, OPEN_PASS: OPEN_PASS, DAY: DAY,
    mulberry32: mulberry32, shuffle: shuffle, validateBank: validateBank, pick: pick,
    gradeChoice: gradeChoice, rubricScore: rubricScore, nextBox: nextBox, dueAt: dueAt,
    emptyState: emptyState, applyAttempt: applyAttempt, reviewList: reviewList, wrongIds: wrongIds,
    stats: stats, summarize: summarize,
    timerStart: timerStart, timerPause: timerPause, timerResume: timerResume, timerElapsed: timerElapsed, timerRemaining: timerRemaining, fmt: fmt, fmtElapsed: fmtElapsed,
    csvCell: csvCell, iso: iso, toCSV: toCSV, toMarkdown: toMarkdown, backup: backup, restore: restore
  };
});

