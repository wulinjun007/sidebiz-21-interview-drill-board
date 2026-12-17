// t1_core.mjs — drill-core 单元测试，期望值手算后写入
import { createRequire } from 'module';
const require = createRequire(import.meta.url);
const C = require('../lib/drill-core.js');
const B = JSON.parse(JSON.stringify(require('../data/bank.js')));
let pass = 0, fail = 0, neg = 0; const out = [];
const eq = (name, got, exp, isNeg) => { const ok = JSON.stringify(got) === JSON.stringify(exp); ok ? pass++ : fail++; if (isNeg) neg++; out.push((ok ? 'PASS ' : 'FAIL ') + name + (ok ? '' : '  got=' + JSON.stringify(got) + ' exp=' + JSON.stringify(exp))); };
const has = (name, errs, sub) => eq(name, errs.some(e => e.includes(sub)), true, true);
const clone = () => JSON.parse(JSON.stringify(B));
const q = id => B.questions.find(x => x.id === id);

eq('题库校验通过', C.validateBank(B), []);
eq('题量 40', B.questions.length, 40);
let b;
b = clone(); b.questions[1].id = 'G01'; has('重复 id', C.validateBank(b), 'id 重复');
b = clone(); b.questions[0].answer = 4; has('单选下标越界', C.validateBank(b), '答案下标越界');
b = clone(); q2(b, 'G03').answers = [0]; has('多选只有 1 个正确项', C.validateBank(b), '至少 2 个正确项');
b = clone(); q2(b, 'G03').answers = [0, 1, 2, 3]; has('多选全对', C.validateBank(b), '不能全选都对');
b = clone(); q2(b, 'G04').explain = ''; has('缺解析', C.validateBank(b), '缺解析');
b = clone(); q2(b, 'G04').source = 'nope'; has('引用不存在的来源', C.validateBank(b), '不存在的来源');
b = clone(); q2(b, 'G05').timeSec = 10; has('开放题时长过短', C.validateBank(b), '30–600');
b = clone(); q2(b, 'G05').stem = q2(b, 'G04').stem.replace('？', '?') + ' '; has('题干只差标点也算重复', C.validateBank(b), '题干与 G04 重复');
b = clone(); b.sources[0].url = 'http://x.example'; has('来源非 https', C.validateBank(b), '不是 https');
b = clone(); q2(b, 'G01').cat = 'xx'; has('分类不存在', C.validateBank(b), '分类不存在');
function q2(bk, id) { return bk.questions.find(x => x.id === id); }

const arr = [0,1,2,3,4,5,6,7,8,9];
eq('洗牌可复现', C.shuffle(arr, 7), C.shuffle(arr, 7));
eq('洗牌是排列', C.shuffle(arr, 7).slice().sort((a, b) => a - b), arr);
eq('不同种子结果不同', JSON.stringify(C.shuffle(arr, 7)) !== JSON.stringify(C.shuffle(arr, 8)), true);
eq('按分类抽 3 题', C.pick(B, { category: 'hmi', n: 3, seed: 3 }).map(x => x.cat), ['hmi', 'hmi', 'hmi']);
eq('开放题共 13 道', C.pick(B, { types: ['open'] }).length, 13);
eq('按 id 抽', C.pick(B, { ids: ['H01', 'G02'], mode: 'ordered' }).map(x => x.id), ['G02', 'H01']);

eq('单选对', C.gradeChoice(q('G01'), 0), { correct: true, score: 1 });
eq('单选错', C.gradeChoice(q('G01'), 1), { correct: false, score: 0 }, true);
eq('多选全对', C.gradeChoice(q('G03'), [0, 1, 3]), { correct: true, score: 1 });
eq('多选顺序无关', C.gradeChoice(q('G03'), [3, 1, 0]), { correct: true, score: 1 });
eq('多选漏选 2/3', C.gradeChoice(q('G03'), [0, 1]), { correct: false, score: 0.67 }, true);
eq('多选错选扣分 (2-1)/3', C.gradeChoice(q('G03'), [0, 1, 2]), { correct: false, score: 0.33 }, true);
eq('多选只选错项', C.gradeChoice(q('G03'), [2]), { correct: false, score: 0 }, true);
eq('多选重复点击去重', C.gradeChoice(q('G03'), [0, 0, 1, 3]), { correct: true, score: 1 });

const R = B.rubric;
eq('自评 3/4/2/3', C.rubricScore(R, { structure: 3, evidence: 4, tradeoff: 2, user: 3 }), { total: 12, max: 16, avg: 3, level: '好', pass: true });
eq('自评 2/2/3/2 不过关', C.rubricScore(R, { structure: 2, evidence: 2, tradeoff: 3, user: 2 }), { total: 9, max: 16, avg: 2.25, level: '合格', pass: false });
eq('自评 1/2/1/2', C.rubricScore(R, { structure: 1, evidence: 2, tradeoff: 1, user: 2 }).level, '待加强');
eq('自评缺一项', C.rubricScore(R, { structure: 3, evidence: 3, tradeoff: 3 }), null, true);
eq('自评超出 1–4', C.rubricScore(R, { structure: 5, evidence: 3, tradeoff: 3, user: 3 }), null, true);
eq('自评非整数', C.rubricScore(R, { structure: 2.5, evidence: 3, tradeoff: 3, user: 3 }), null, true);

const T0 = 1765929600000, DAY = 86400000;
let st = C.emptyState();
st = C.applyAttempt(st, q('G02'), { correct: false, score: 0 }, T0);
eq('首次答错进 1 盒，当天复习', [st.items.G02.box, st.items.G02.due], [1, T0]);
st = C.applyAttempt(st, q('G02'), { correct: true, score: 1 }, T0 + 10);
eq('答对升 2 盒，+1 天', [st.items.G02.box, st.items.G02.due], [2, T0 + 10 + DAY]);
st = C.applyAttempt(st, q('G02'), { correct: true, score: 1 }, T0 + 20);
eq('再对升 3 盒，+3 天', [st.items.G02.box, st.items.G02.due], [3, T0 + 20 + 3 * DAY]);
st = C.applyAttempt(st, q('G02'), { correct: false, score: 0 }, T0 + 30);
eq('答错回 1 盒', [st.items.G02.box, st.items.G02.attempts, st.items.G02.wrong], [1, 4, 2]);
st = C.applyAttempt(C.emptyState(), q('G01'), { correct: true, score: 1 }, T0);
eq('首次答对直接 2 盒', st.items.G01.box, 2);
eq('5 盒封顶', C.nextBox(5, true), 5);

const s2 = { v: 1, log: [], sessions: [], items: {
  G01: { box: 1, due: T0, wrong: 1, attempts: 1 }, G02: { box: 3, due: T0 - 1, wrong: 1, attempts: 3 },
  G03: { box: 2, due: T0 + DAY, wrong: 1, attempts: 2 }, G04: { box: 2, due: T0 - DAY, wrong: 0, attempts: 1 },
  G05: { box: 5, due: T0 - DAY, wrong: 1, attempts: 6 }, ZZZ: { box: 1, due: 0, wrong: 1, attempts: 1 } } };
eq('到期错题：盒号小的在前，未到期/没错过/已毕业/不在题库的排除', C.reviewList(s2, B, T0), ['G01', 'G02']);
eq('错题总表', C.wrongIds(s2), ['G01', 'G02', 'G03', 'G05', 'ZZZ']);

let s3 = C.emptyState();
s3 = C.applyAttempt(s3, q('G01'), { correct: true, score: 1 }, T0);
s3 = C.applyAttempt(s3, q('G03'), { correct: false, score: 0.67 }, T0);
s3 = C.applyAttempt(s3, q('G05'), { correct: true, score: 0.75, ratings: { structure: 3, evidence: 3, tradeoff: 3, user: 3 } }, T0);
s3 = C.applyAttempt(s3, q('H01'), { correct: false, score: 0 }, T0);
const S = C.stats(s3, B);
eq('游戏交互统计', [S.game.attempts, S.game.correct, S.game.rate, S.game.rubricAvg], [3, 2, 66.7, 3]);
eq('HMI 统计', [S.hmi.attempts, S.hmi.rate, S.hmi.rubricAvg], [1, 0, null]);
eq('未作答分类', S.portfolio.rate, null);
eq('结果页汇总', C.summarize([{ correct: true, score: 1 }, { correct: false, score: 0.67 }, { correct: false, score: 0 }]), { n: 3, correct: 1, score: 1.67, pct: 55.7 });

let t = C.timerStart(60000, 1000);
eq('计时 10 秒后剩 50 秒', C.timerRemaining(t, 11000), 50000);
t = C.timerPause(t, 11000);
eq('暂停期间不走', C.timerRemaining(t, 31000), 50000);
eq('重复暂停不改变', C.timerPause(t, 20000).pausedAt, 11000);
t = C.timerResume(t, 31000);
eq('恢复后继续走', C.timerRemaining(t, 41000), 40000);
eq('超时为 0', C.timerRemaining(t, 999999), 0);
eq('已用时间向下取整（16.4 秒显示 0:16）', [C.fmtElapsed(16400), C.fmtElapsed(59999)], ['0:16', '0:59']);
eq('格式化', [C.fmt(40000), C.fmt(61000), C.fmt(999), C.fmt(0)], ['0:40', '1:01', '0:01', '0:00']);

eq('CSV 公式防护', C.csvCell('=SUM(A1)'), "'=SUM(A1)", true);
eq('CSV 负号开头', C.csvCell('-1+1'), "'-1+1", true);
eq('CSV 逗号加引号', C.csvCell('a,b'), '"a,b"');
eq('CSV 引号转义', C.csvCell('说 "好"'), '"说 ""好"""');
const csv = C.toCSV(s3, B);
eq('CSV 带 BOM', csv.charCodeAt(0), 0xFEFF);
eq('CSV 表头 12 列', csv.slice(1).split('\r\n')[0].split(',').length, 12);
eq('CSV 行数 = 记录数 + 表头', csv.trim().split('\r\n').length, 5);
eq('上海时间', C.iso(0), '1970-01-01 08:00:00 (UTC+8)');
const md = C.toMarkdown(s3, B, T0);
eq('Markdown 含分类行', md.includes('| 游戏交互 | 3 | 66.7% | 3 / 4 |'), true);
eq('Markdown 错题 2 道', md.includes('## 错题（2）'), true);

const bk = C.backup(s3, T0);
eq('备份可还原', C.restore(bk, B).ok && C.restore(bk, B).state.log.length, 4);
eq('非 JSON', C.restore('{oops', B).error, '不是有效的 JSON', true);
eq('别的应用', C.restore(JSON.stringify({ app: 'x', v: 1, state: {} }), B).error, '不是本工具导出的备份文件', true);
const bad1 = JSON.parse(bk); bad1.state.log[1].qid = 'X99';
eq('未知题号', C.restore(JSON.stringify(bad1), B).error, '第 2 条记录格式不对', true);
const bad2 = JSON.parse(bk); bad2.state.log[0].score = 2;
eq('分数越界', C.restore(JSON.stringify(bad2), B).ok, false, true);
const bad3 = JSON.parse(bk); bad3.state.items.G01.box = 9;
eq('盒号越界', C.restore(JSON.stringify(bad3), B).error, '题目状态 G01 格式不对', true);

console.log(out.join('\n'));
console.log('t1: ' + pass + '/' + (pass + fail) + ' 通过，其中反例 ' + neg + ' 条');
process.exitCode = fail ? 1 : 0;

import fsW from 'fs';
fsW.writeFileSync(new URL('./t1_result.json', import.meta.url), JSON.stringify({ pass, total: pass + fail, neg, lines: out }, null, 1));
