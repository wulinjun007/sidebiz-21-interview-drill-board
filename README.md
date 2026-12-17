# 面试刷题板（方向 21）

游戏交互设计与 HMI 岗位的网页刷题和模拟面试工具。40 道自编题：选择题即时判分，开放题计时作答后按四项量表自评，错题按 Leitner 盒子按天复习。记录只存在浏览器 localStorage，可导出 CSV / Markdown / JSON，不联网。

- 在线页面：https://wulinjun007.github.io/sidebiz-21-interview-drill-board/
- 刷题板：https://wulinjun007.github.io/sidebiz-21-interview-drill-board/app.html
- 完整报告：report.md

## 页面

首页按 Apple 产品页与 appleslides.com 的展示节奏重做：深色产品场景 + 浅色论证场景交替，所有图形都由界面、题库与测试数据直接绘制，没有 AI 生成插图。

| 区块 | 内容 |
|---|---|
| Hero | 把面试，练成肌肉记忆；40 题 / 9 道引用 / 3 种练习 / 0 对外请求 |
| 01 立即体验 | 内嵌完整 app.html，支持单独打开与离线文件夹 |
| 02 三种练习 | 刷题、模拟面试、错题本切换展示 + 4 步流程 |
| 03 题库图谱 | 40 格题型分布、分类配比、5 个公开来源与对账口径 |
| 04 方案与价值 | 6 个决策、7 天验证时间线、成功 / 止损线、四档薪资（推断）与定价阶梯（建议值） |
| 05 GitHub 项目 | 20 个仓库核验、Top 3 实测、总分堆叠图、可筛选列表 |
| 06 设计参照 | 本站应用的 6 条设计规范、Design Index 50（按 Star 排序）、全球 12 份公开规范 |
| 07 证据与边界 | 验证结果、第一性原理 7 问、放大 100 倍、20 项风险、20 个思维模型、5 轮迭代 |

## 目录

| 路径 | 内容 |
|---|---|
| index.html / styles.css / site.js / favicon.svg | 新版首页（由 `_gen_site.py` 生成 index.html） |
| app.html / app.js / app.css | 刷题板（可整个文件夹离线打开） |
| data/bank.json、bank.js、bank.schema.json | 题库（自编）和 JSON Schema |
| lib/drill-core.js | 纯函数逻辑：抽题、判分、量表、Leitner、计时、导出、导入校验 |
| samples/ranked-repos.json、verified-repos.json、raw-info.json | 20 个功能相关仓库的核验与评分 |
| samples/design-repos.json | 50 个 GitHub 设计规范 / 组件 / 动效参考仓库（按 Star 排序） |
| samples/global-resources.json | 12 份全球公开规范与指南 |
| samples/sources.json、readme-excerpts.json | 引用原文摘录与仓库 README 摘录 |
| trials/ | 测试脚本和结果：t1 核心、t2 题库、t3 Top 3、t5 页面、t6 离线、shot21 截图与文案 |
| iterations/ | 5 轮去 AI 味记录 |
| _content.py / _sections.py / _gen_site.py | 生成 index.html、report.md |

## 重跑测试

```bash
cd trials
npm i playwright-core@1 axe-core ajv ts-fsrs
node t1_core.mjs && node t2_bank.mjs && node t3_top3.mjs
python3 -m venv .venv && .venv/bin/pip install genanki && .venv/bin/python t3_genanki.py
node t5_app.mjs && node t6_offline.mjs && node shot21.mjs
```

页面重建：

```bash
python3 _gen_site.py
```

题库为作者自编，没有使用任何付费题库或公司真题；引用的公开资料在题目解析中注明出处。分数只用于自我练习，不代表任何公司的面试标准或结果。代码 MIT 许可。
