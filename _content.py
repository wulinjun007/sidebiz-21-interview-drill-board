# -*- coding: utf-8 -*-
# 20 个仓库：(name, 适配40, 协同25, 追踪恢复25, 维护许可10, 状态, 核心机制, 能借给本工具什么, 用在哪, 证据, 试跑指令, 注意/反向对照, 许可备注)
R = [
 ("open-spaced-repetition/ts-fsrs", 36, 22, 24, 9, "实测通过", "FSRS 间隔重复调度：按评分（Again / Hard / Good / Easy）算下次复习时间", "和本工具的 Leitner 盒子做对照；题量上百后可换成 FSRS", "错题本调度", "t3：连续 Good 间隔 0.2 → 24 → 48 小时；Again 后回到 0.2 小时", "cd trials && npm i ts-fsrs && node t3_top3.mjs", "首次学习有 1 分钟、10 分钟两个学习步，适合大量卡片；40 题时 Leitner 更好解释", "MIT"),
 ("ajv-validator/ajv", 30, 24, 20, 10, "实测通过", "把 JSON Schema 编译成校验函数，返回出错字段路径", "题库和第三方题包加载前先过 Schema", "data/bank.schema.json", "t3：正式题库通过；答案写成字符串、缺解析、未知题型 3 个反例被拒；答案下标越界查不出", "cd trials && npm i ajv && node t3_top3.mjs", "跨字段规则（答案下标是否在选项范围内）Schema 表达不了，由 drill-core 补查", "MIT"),
 ("kerrickstaley/genanki", 32, 22, 20, 8, "实测通过", "用 Python 生成 Anki 牌组文件（.apkg）", "含讲解版可附送 Anki 牌组，买家在手机上复习", "含讲解版的附件", "t3：40 条笔记、40 张卡、5 个分类标签，文件 82,138 字节", "cd trials && python3 -m venv .venv && .venv/bin/pip install genanki && .venv/bin/python t3_genanki.py", "README 写明与 Anki 官方无关；.apkg 没有在 Anki 桌面版里导入过（受限）", "MIT"),
 ("ankitects/anki", 30, 18, 25, 8, "只读核验", "间隔重复桌面应用，牌组格式是 zip 包里的 SQLite", "导出格式兼容 Anki，复习交给成熟应用", "genanki 导出的目标格式", "LICENSE 文件写明 AGPL-3.0-or-later（GitHub 接口显示 NOASSERTION）", "在 Anki 桌面版：文件 → 导入 → 选 trials/out/drill-board.apkg", "AGPL：只做格式兼容，不复制代码", "AGPL-3.0-or-later"),
 ("open-spaced-repetition/fsrs4anki", 26, 15, 22, 8, "只读核验", "FSRS 在 Anki 里的调度器和参数优化", "用户记录攒到几百条后，再考虑个性化复习间隔", "v0.2 备选", "README：基于 FSRS 算法的 Anki 调度器", "git clone https://github.com/open-spaced-repetition/fsrs4anki", "参数优化需要大量复习记录，MVP 用不上", "MIT"),
 ("st3v3nmw/obsidian-spaced-repetition", 26, 16, 20, 9, "只读核验", "在 Obsidian 笔记里写卡片，用 FSRS 或 SM-2 复习", "导出的 Markdown 复盘可以放进你的笔记库", "Markdown 导出", "README：支持 FSRS 和 SM-2 两种算法", "在 Obsidian 社区插件里搜索 Spaced Repetition", "Obsidian 插件生态，和本工具只在文件层面衔接", "MIT"),
 ("eudoxia0/hashcards", 25, 14, 20, 9, "只读核验", "纯文本卡片，卡片按内容哈希识别，改了题目进度会重置", "题目改动后要不要重置错题进度，可以参照它的规则", "题库版本升级", "README：Content Addressable，编辑卡片会重置进度", "cargo install hashcards（需 Rust，未试）", "本工具按题号识别，题目改字不重置进度；改了答案要手动提醒用户", "Apache-2.0"),
 ("wingkwong/react-quiz-component", 32, 16, 12, 9, "只读核验", "JSON 驱动的 React 测验组件：计分、计时、即时反馈", "题目 JSON 字段（题干、选项、解析）的设计参考", "data/bank.json 字段", "README：JSON-powered React quizzes with scoring, timers, feedback", "npm i react-quiz-component", "要引入 React；本工具不用框架，页面可离线打开", "MIT"),
 ("cognitive-engineering-lab/mdbook-quiz", 28, 18, 14, 9, "只读核验", "mdBook 预处理器，在 Markdown 书里嵌入交互测验", "题目写成文本文件、随文档一起发布的做法", "题包格式备选", "README：interactive quizzes for Markdown", "cargo install mdbook-quiz --locked（需 Rust，未试）", "依赖 mdBook 和 Rust 工具链", "Apache-2.0"),
 ("surveyjs/survey-library", 26, 18, 12, 10, "只读核验", "JSON 定义的表单和测验库，支持计分问卷、条件逻辑", "如果以后要做“HMI 基础认知测评”的分支问卷，可以参考", "二期测评", "README：quizzes, scored surveys, calculator forms", "npm i survey-core survey-js-ui", "README 写明提交的数据可发往任意后端；本工具不发送数据", "MIT"),
 ("jspsych/jspsych", 22, 16, 16, 10, "只读核验", "浏览器行为实验框架，按时间线记录按键和反应时", "计时和逐题记录的严谨做法：每条记录都带时间戳和用时", "trials 计时测试的参照", "README：creating behavioral experiments that run in a web browser", "npm i jspsych", "面向心理学实验，界面和题型不贴合面试练习", "MIT"),
 ("microsoft/playwright", 22, 20, 15, 10, "实测通过", "浏览器自动化；page.clock 可以接管页面时间", "计时功能用假时钟测：快进 61 秒、暂停 60 秒", "trials/t5_app.mjs", "t5：60 项通过，包括超时自动提交、暂停不走", "cd trials && npm i playwright-core && node t5_app.mjs", "测试用的是 Playwright 自带 Chromium 160；Safari、Firefox 没测", "Apache-2.0"),
 ("dequelabs/axe-core", 18, 20, 12, 10, "实测通过", "页面无障碍自动检查", "每个功能页都跑一遍，并用无名按钮做反例", "trials/t5_app.mjs", "t5：设置、作答、自评、错题本、记录 5 个状态 0 违规；反例能被查出", "cd trials && npm i axe-core && node t5_app.mjs", "自动检查覆盖不了读屏实际体验", "MPL-2.0"),
 ("IliaLarchenko/Interviewer", 30, 12, 10, 6, "只读核验", "AI 模拟技术面试：大模型提问、语音转文字、给反馈", "“先答再看反馈”的流程；本工具用量表自评代替 AI", "对照：不接 AI 的理由", "README：Mock tech interview with AI；需要配置模型 API", "git clone https://github.com/IliaLarchenko/Interviewer（需要 API key，未试）", "要联网和 API key；最后提交 2024-08", "Apache-2.0"),
 ("Matt-Hulme/grill-my-game", 30, 12, 12, 6, "只读核验", "给 Claude Code / Codex 用的游戏设计追问：一次问一个问题，挑战设计决定", "开放题的追问写法：一次只问一个点", "开放题要点设计", "README：A game design interview for Claude Code and Codex", "按 README 在 Claude Code 或 Codex 里安装（未试）", "7★，2026-12 新项目，维护情况待观察", "MIT"),
 ("Tameyer41/liftoff", 28, 10, 10, 5, "只读核验", "AI 模拟面试：录视频，转文字后给反馈", "演示里“作答 → 反馈”的节奏", "演示分镜参考", "README：Mock Interview Simulator with AI-Powered Feedback", "按 README 部署到 Vercel（需要第三方 API，未试）", "要上传录音录像到第三方服务，隐私面大；2023-06 后无提交", "MIT"),
 ("scottaohara/accessibility_interview_questions", 30, 8, 6, 6, "只读核验", "无障碍面试题：不考背规范，用问题引出解决思路", "出题原则：少考背诵，多考判断和取舍", "开放题写法", "README：stay away from asking people to recite specifications", "在 GitHub 上阅读 README", "最后提交 2021-12；题目是英文网页方向", "MIT"),
 ("yangshun/tech-interview-handbook", 24, 10, 8, 9, "只读核验", "工程师面试准备资料，含行为面试题和准备方法", "行为题的组织方式（STAR）", "M05、P02 等开放题", "README：free and curated technical interview preparation materials", "在 GitHub 上阅读 README", "面向软件工程师，设计岗只能借方法", "MIT"),
 ("oppia/oppia", 22, 12, 14, 10, "只读核验", "互动课程平台，按学生答案分类给不同反馈", "多选题部分正确时给针对性反馈的思路", "v0.2 备选", "仓库描述：A free, online learning platform", "按 README 本地部署（体量大，未试）", "完整平台，体量远超本工具", "Apache-2.0"),
 ("Ebazhanov/linkedin-skill-assessments-quizzes", 10, 5, 5, 6, "反例", "收录平台技能测评题和答案", "不照做：说明为什么本工具题库要自编", "风险清单", "README：LinkedIn 测评 2023-12 下线，仓库仍保留题目", "在 GitHub 上阅读 README", "整理平台测评原题的做法有版权和平台条款风险", "AGPL-3.0"),
]
EXCLUDED = [
 ("bonartm/quizdown-js", "仓库已归档（archived）"),
 ("Francis1998/China-game-design-interview", "仓库没有任何提交，无法核验"),
 ("charliegerard/mock-interview-questions", "没有许可证，最后提交 2021-06"),
 ("Devinterview-io/ux-design-interview-questions", "没有许可证；README 把完整答案导向外部网站"),
 ("SafdarJamal/quiz-app", "通用知识问答，和设计岗面试关系弱"),
]
