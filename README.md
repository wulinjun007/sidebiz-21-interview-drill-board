# 面试刷题板（方向 21）

游戏交互设计与 HMI 岗位的网页刷题和模拟面试工具。40 道自编题：选择题即时判分，开放题计时作答后按四项量表自评，错题按 Leitner 盒子按天复习。记录只存在浏览器 localStorage，可导出 CSV / Markdown / JSON，不联网。

- 在线页面：https://wulinjun007.github.io/sidebiz-21-interview-drill-board/
- 刷题板：https://wulinjun007.github.io/sidebiz-21-interview-drill-board/app.html
- 完整报告：report.md

## 目录

| 路径 | 内容 |
|---|---|
| app.html / app.js / app.css | 刷题板（可整个文件夹离线打开） |
| data/bank.json、bank.js、bank.schema.json | 题库（自编）和 JSON Schema |
| lib/drill-core.js | 纯函数逻辑：抽题、判分、量表、Leitner、计时、导出、导入校验 |
| samples/ | 仓库核验记录、README 摘录、引用原文摘录（sources.json） |
| trials/ | 测试脚本和结果：t1 核心、t2 题库、t3 Top 3、t5 页面、t6 离线、shot21 截图与文案 |
| iterations/ | 5 轮去 AI 味记录 |
| _content.py / _sections.py / _gen_site.py | 生成 index.html 和 report.md |

## 重跑测试

```bash
cd trials
npm i playwright-core@1 axe-core ajv ts-fsrs
node t1_core.mjs && node t2_bank.mjs && node t3_top3.mjs
python3 -m venv .venv && .venv/bin/pip install genanki && .venv/bin/python t3_genanki.py
node t5_app.mjs && node t6_offline.mjs && node shot21.mjs
```

题库为作者自编，没有使用任何付费题库或公司真题；引用的公开资料在题目解析中注明出处。分数只用于自我练习，不代表任何公司的面试标准或结果。插图为 AI 生成。

代码 MIT 许可。
