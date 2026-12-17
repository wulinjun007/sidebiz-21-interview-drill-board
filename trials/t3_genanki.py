# t3_genanki.py — 用 genanki 把题库导出成 Anki 牌组，再解包检查 sqlite 里的笔记数
import json, zipfile, sqlite3, tempfile, os, html, genanki
B = json.load(open(os.path.join(os.path.dirname(__file__), '..', 'data', 'bank.json'), encoding='utf-8'))
model = genanki.Model(1607392319, 'drill-board-basic', fields=[{'name': 'Front'}, {'name': 'Back'}],
  templates=[{'name': 'Card 1', 'qfmt': '{{Front}}', 'afmt': '{{FrontSide}}<hr id=answer>{{Back}}'}])
deck = genanki.Deck(2059400110, '游戏交互 × HMI 面试练习')
L = 'ABCDEF'
for q in B['questions']:
    e = html.escape
    if q['type'] in ('single', 'multi'):
        front = e(q['stem']) + '<br>' + '<br>'.join(L[i] + '. ' + e(o) for i, o in enumerate(q['options']))
        ans = [q['answer']] if q['type'] == 'single' else q['answers']
        back = '答案：' + ''.join(L[i] for i in ans) + '<br>' + e(q['explain'])
    else:
        front = e(q['stem'])
        back = '要点：<br>' + '<br>'.join('· ' + e(p) for p in q['points']) + '<br>' + e(q['explain'])
    deck.add_note(genanki.Note(model=model, fields=[front, back], guid=genanki.guid_for('drill-board', q['id']), tags=[q['cat']]))
out = os.path.join(os.path.dirname(__file__), 'out'); os.makedirs(out, exist_ok=True)
p = os.path.join(out, 'drill-board.apkg'); genanki.Package(deck).write_to_file(p)
z = zipfile.ZipFile(p); names = z.namelist()
d = tempfile.mkdtemp(); z.extract('collection.anki2', d)
con = sqlite3.connect(os.path.join(d, 'collection.anki2'))
n = con.execute('select count(*) from notes').fetchone()[0]
c = con.execute('select count(*) from cards').fetchone()[0]
tags = sorted(set(t.strip() for (t,) in con.execute('select tags from notes')))
sample = con.execute('select flds from notes limit 1').fetchone()[0].split('\x1f')[1][:40]
r = {'apkgBytes': os.path.getsize(p), 'zipEntries': names, 'notes': n, 'cards': c, 'tags': tags, 'sampleBack': sample}
json.dump(r, open(os.path.join(os.path.dirname(__file__), 't3_genanki_result.json'), 'w'), ensure_ascii=False, indent=1)
print(r)
print('t3(genanki):', 'PASS' if n == len(B['questions']) == c and len(tags) == 5 else 'FAIL', n, '条笔记')
