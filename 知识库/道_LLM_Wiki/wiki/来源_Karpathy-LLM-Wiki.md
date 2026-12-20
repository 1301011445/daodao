---
标题: Karpathy LLM Wiki（gist）
标签: [来源, 知识管理, LLM]
来源: [raw/karpathy-llm-wiki.md]
更新: 2026-12-19
---

Karpathy 于 2026-04-04 发布的 gist《LLM Wiki》（gist id `442a6bf555914893e9891c11519de94f`，共 75 行 / 11,985 字节，raw 层已存哈希）。定位是一份「想法文件」：不是库，不是框架，是拿给 LLM Agent 照着自己搭个人知识库的范式说明。

一句话：**别每次提问都去翻原始文档（RAG），让 LLM 把读到的来源增量编译成一套持续维护、互相链接的 markdown wiki。**

结构（按原文顺序）：
- 核心想法（第 9–23 行）→ 见 `[[概念_编译式知识库]]`
- 架构三层：原始来源 / wiki / schema（第 25–33 行）→ 见 `[[概念_三层架构]]`
- 三个操作：摄入 / 查询 / 体检（第 35–41 行）→ 见 `[[概念_摄入-查询-体检]]`
- 索引与日志：index.md 内容型、log.md 时间型（第 43–49 行）
- 可选 CLI 工具：qmd（本地 BM25/向量混合 + 重排）、自写搜索脚本（第 51–53 行）
- 技巧（第 55–62 行）：Obsidian Web Clipper、图片落本地、图谱视图、Marp、Dataview、wiki 就是 git 仓库
- 为什么成立（第 64–70 行）：维护成本趋近于零；人管选源、提问、判断，LLM 管其余
- 注（第 73–75 行）：故意写得抽象，具体目录、页面格式、工具都按自己领域来。

原文可核验的几句：
- 「the wiki is a persistent, compounding artifact」（第 13 行）
- 「The human's job is to curate sources, direct the analysis, ask good questions... The LLM's job is everything else.」（第 68 行）
- 「index.md is content-oriented... log.md is chronological」（第 47–49 行）

溯源到本 wiki 的落地：`[[实体_道知识库]]`、`[[概念_摄入-查询-体检]]`。