// t3_top3.mjs — Top 3 仓库实测：ajv（题库 JSON Schema 校验）、ts-fsrs（与 Leitner 间隔对比）、genanki（导出 Anki 牌组，见 t3_genanki.py）
import { createRequire } from 'module';
import fs from 'fs';
const require = createRequire(import.meta.url);
const Ajv = require('ajv');
const { fsrs, createEmptyCard, Rating, generatorParameters } = require('ts-fsrs');
const C = require('../lib/drill-core.js');
const B = require('../data/bank.js');
const schema = JSON.parse(fs.readFileSync(new URL('../data/bank.schema.json', import.meta.url)));
const res = { ajv: {}, fsrs: {} }; let pass = 0, fail = 0; const out = [];
const ok = (n, c, i = '') => { c ? pass++ : fail++; out.push((c ? 'PASS ' : 'FAIL ') + n + (c ? '' : '  ' + i)); };
const ajv = new Ajv({ allErrors: true });
const validate = ajv.compile(schema);
ok('ajv: 正式题库通过 Schema', validate(B), JSON.stringify(validate.errors));
const clone = () => JSON.parse(JSON.stringify(B));
let b = clone(); b.questions[0].answer = '0'; ok('ajv 反例: 答案写成字符串被拒', !validate(b)); res.ajv.stringAnswer = validate.errors && validate.errors[0].instancePath;
b = clone(); delete b.questions[3].explain; ok('ajv 反例: 缺解析被拒', !validate(b)); res.ajv.noExplain = validate.errors && validate.errors[0].instancePath;
b = clone(); b.questions[4].type = 'essay'; ok('ajv 反例: 未知题型被拒', !validate(b));
b = clone(); b.questions[0].answer = 9;
const ajvPass = validate(b), coreErr = C.validateBank(b);
ok('ajv 局限: 答案下标越界 Schema 查不出，需要 drill-core 补查', ajvPass === true && coreErr.some(e => e.includes('越界')));
res.ajv.crossFieldGap = { ajvValid: ajvPass, coreErrors: coreErr };

const T0 = new Date('2026-12-17T02:00:00Z');
const f = fsrs(generatorParameters({ enable_fuzz: false }));
let card = createEmptyCard(T0); let now = T0; const seq = [Rating.Again, Rating.Good, Rating.Good, Rating.Good, Rating.Again, Rating.Good];
const rows = []; let box = 0;
for (const r of seq) {
  const rec = f.next(card, now, r); card = rec.card;
  const okR = r !== Rating.Again; box = box === 0 ? (okR ? 2 : 1) : C.nextBox(box, okR);
  rows.push({ at: now.toISOString(), rating: r === Rating.Again ? 'Again' : 'Good', fsrsDueHours: Math.round((card.due - now) / 36e5 * 10) / 10, leitnerBox: box, leitnerDays: C.INTERVALS[box - 1] });
  now = card.due;
}
res.fsrs.rows = rows;
ok('ts-fsrs: 连续 Good 时间隔递增', rows[2].fsrsDueHours < rows[3].fsrsDueHours);
ok('ts-fsrs: Again 后间隔变短', rows[4].fsrsDueHours < rows[3].fsrsDueHours);
res.pass = pass; res.total = pass + fail; res.lines = out; res.tsFsrsVersion = JSON.parse(fs.readFileSync(new URL('./node_modules/ts-fsrs/package.json', import.meta.url))).version; res.ajvVersion = require('ajv/package.json').version;
fs.writeFileSync(new URL('./t3_result.json', import.meta.url), JSON.stringify(res, null, 1));
console.log(out.join('\n')); console.table(rows);
console.log('t3(js): ' + pass + '/' + (pass + fail) + ' 通过');
process.exitCode = fail ? 1 : 0;
