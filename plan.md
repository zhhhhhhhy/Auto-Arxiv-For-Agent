# arXiv 论文自动爬取 Agent 规划

## 1. 项目目标

构建一个自动从 arXiv 获取智能体 Agent 方向论文信息的 Agent，用于按 Agent 子方向、关键词、作者、时间窗口等条件定期检索论文，保存结构化元数据和结构化论文总结，并支持后续扩展为论文下载、主题聚类、通知推送或研究报告生成系统。

核心目标：

- 自动查询 arXiv 论文元数据。
- 检索范围只聚焦智能体 Agent 方向文章。
- 支持按配置文件管理 Agent 子方向、分类、关键词和更新频率。
- 对新增论文进行去重、增量更新和状态记录。
- 为每篇论文生成结构化总结，包括论文想解决的问题、论文难点、解决思路和具体解决方式。
- 将论文信息持久化，便于后续检索、分析和通知。
- 按智能体研究方向规划本地文件夹，保存原论文 PDF、元数据和论文描述。
- 遵守 arXiv API 使用限制，避免高频请求和违规分发 PDF。

## 2. 合规与外部约束

优先使用 arXiv 官方 API，而不是直接爬取网页 HTML。

需要遵守的约束：

- legacy arXiv API、RSS、OAI-PMH 等接口应限制为每 3 秒最多 1 次请求，并保持单连接请求。
- 大结果集应分页获取，避免一次性请求过大数据。
- 描述性元数据可以存储、转换和分享。
- PDF、源文件等全文内容不应在未确认许可的情况下作为公开服务二次分发。
- 若未来需要批量元数据采集，应评估 OAI-PMH；若需要大规模全文数据，应评估 arXiv 官方 bulk data / S3 方案。

参考资料：

- arXiv API User's Manual: https://info.arxiv.org/help/api/user-manual.html
- Terms of Use for arXiv APIs: https://info.arxiv.org/help/api/tou.html
- arXiv OAI-PMH: https://info.arxiv.org/help/oa/index.html
- arXiv Full Text via S3: https://info.arxiv.org/help/bulk_data_s3.html

## 3. 功能范围

### 3.1 MVP 功能

- 检索范围限定：
  - 只搜索智能体 Agent 方向论文。
  - 不做通用全学科论文爬取。
  - 通过分类、关键词和排除词共同约束结果，降低无关论文比例。
- 配置检索任务：
  - arXiv 分类优先覆盖 `cs.AI`、`cs.CL`、`cs.MA`、`cs.LG`、`stat.ML`、`cs.RO`、`cs.SE`。
  - Agent 关键词，例如 `agent`、`LLM agent`、`autonomous agent`、`multi-agent`、`tool use`、`planning agent`、`web agent`、`software agent`、`embodied agent`、`retrieval augmented generation`。
  - 排除明显无关词，例如仅指代 chemical agent、biological agent、insurance agent 等非研究智能体语境的文章。
  - 作者、标题、摘要字段检索。
  - 时间窗口与最大返回数量。
- 调用 arXiv API：
  - 使用 `search_query`、`start`、`max_results`、`sortBy`、`sortOrder`。
  - 支持分页。
  - 请求之间加入至少 3 秒限速。
- 解析 Atom XML 响应：
  - arXiv ID。
  - 标题。
  - 作者列表。
  - 摘要。
  - 分类。
  - 发布时间。
  - 更新时间。
  - DOI、journal reference、comment 等可选字段。
  - abstract URL、PDF URL。
- 数据持久化：
  - 首版不使用 SQLite 或外部数据库。
  - 直接在项目文件夹下使用 JSON 索引文件和论文目录。
  - 以 arXiv ID 作为唯一键。
  - 支持增量更新和重复跳过。
- 论文结构化总结：
  - 为每篇论文生成 Markdown 描述文件。
  - 总结字段固定为：
    - 论文想解决的问题。
    - 论文的难点。
    - 论文解决思路。
    - 论文的解决方式。
  - 总结可以先基于标题、摘要和元数据生成；后续可基于已保存 PDF 做全文增强。
- 本地文件存储：
  - 按智能体子方向创建文件夹。
  - 每篇论文独立目录保存原论文 PDF、论文描述、元数据和链接。
  - 目录结构为 `data/{论文分类}/{论文名}/paper.pdf + summary.md`。
  - 每个方向目录生成 `data/{论文分类}/summary.md`，汇总该方向下每一篇论文的总结。
  - 下载 PDF 前先检索本地已有 `metadata.yaml` 和 `paper.pdf`，同一 arXiv ID 已存在时复用本地文件，避免重复下载。
  - 支持同一篇论文命中多个方向时通过主方向存储、其他方向建立索引或引用。
- 运行方式：
  - 命令行一次性运行。
  - 支持定时任务模式。
- 输出结果：
  - 控制台运行摘要。
  - 项目内 JSON 索引。
  - 可选 Markdown/JSON 导出。

### 3.2 智能体方向分类

首版使用固定 taxonomy，并应随着实际论文热点继续调整。

建议方向：

- `llm_agents`：大语言模型智能体、角色智能体、通用任务智能体。
- `tool_use_agents`：工具调用、函数调用、API 使用、环境交互。
- `planning_reasoning_agents`：规划、推理、任务分解、反思、自我改进。
- `rag_memory_agents`：检索增强、长期记忆、知识库增强智能体。
- `multi_agent_systems`：多智能体协作、博弈、通信、群体智能。
- `web_agents`：网页浏览、Web 导航、浏览器自动化智能体。
- `software_engineering_agents`：代码生成、程序修复、软件工程智能体。
- `embodied_robot_agents`：具身智能、机器人智能体、视觉语言动作模型。
- `evaluation_safety_agents`：智能体评测、可靠性、安全、对齐、越狱防护。
- `workflow_orchestration_agents`：Agent 工作流、编排框架、复合 AI 系统、运行链路。
- `agentic_rl_agents`：Agentic RL、奖励建模、轨迹优化、自博弈训练。
- `self_evolving_agents`：自进化、自改进、持续学习、经验驱动优化。
- `multimodal_agents`：多模态理解、视频/图像/音频智能体、视觉语言智能体。
- `gui_computer_control_agents`：GUI 操作、电脑使用、桌面/移动端控制智能体。
- `agent_protocol_infrastructure`：MCP/A2A 类协议、Agent 运行时、中间件、互操作基础设施。
- `agent_security_privacy`：提示注入、工具劫持、权限控制、隐私保护、沙箱与零信任。
- `scientific_discovery_agents`：AI Scientist、科研发现、文献分析、假设生成、实验设计。
- `healthcare_medical_agents`：医疗问答、临床推理、诊断辅助、患者交互、医疗工作流。
- `education_tutoring_agents`：教育辅导、个性化学习、教学反馈、学生/教师智能体。
- `finance_business_agents`：金融分析、交易辅助、投资组合、业务流程自动化。
- `social_simulation_agents`：生成式社会仿真、角色智能体、群体互动、人机社会行为。
- `personal_assistant_agents`：个人助理、长期偏好建模、日程邮件、主动任务支持。

每个方向需要配置：

- 方向名称。
- arXiv 分类范围。
- 正向关键词。
- 排除关键词。
- 优先级。
- 存储目录名。

### 3.3 每篇论文总结要求

每篇论文需要生成一个结构化描述文件 `summary.md`，至少包含以下内容：

```markdown
# Paper Title

## 基本信息

- arXiv ID:
- 发布时间:
- 更新时间:
- 作者:
- 分类:
- PDF:
- 主要方向:
- 命中关键词:

## 论文想解决的问题

说明论文关注的研究问题、任务场景和现实动机。

## 论文的难点

说明该问题为什么困难，包括环境复杂性、推理链长、工具调用不稳定、多智能体协调、数据不足、评测困难等。

## 论文解决思路

概括论文提出的核心想法，例如新框架、新训练方法、新评测基准、新记忆机制、新规划方式或新协作机制。

## 论文的解决方式

描述论文具体怎么做，包括模型结构、算法流程、数据构造、实验设置、系统模块和关键实现步骤。

## 简短评价

记录该论文对 Agent 方向的可能价值、适用场景和后续可跟进问题。
```

总结生成策略：

- MVP 阶段先基于标题、摘要、comment、category 等元数据生成初步总结。
- 若摘要信息不足，应在对应字段标记“摘要信息不足，需阅读全文确认”。
- 后续若启用 PDF 下载和解析，可用全文重新生成更完整的总结。
- 总结结果需要可人工编辑，后续运行不应无条件覆盖人工修改。

### 3.4 后续扩展

- 论文 PDF 保存：
  - 默认下载原论文 PDF 到本地论文目录。
  - 记录 PDF URL 和本地 PDF 路径。
  - 避免将批量 PDF 作为公开服务二次分发。
- 论文总结增强：
  - 使用 LLM 对摘要或全文进行中文总结。
  - 生成研究方向、方法、数据集、贡献点、局限性、复现难度等标签。
- 研究日报/周报：
  - 按主题生成 Markdown 报告。
  - 支持邮件、飞书、Slack、Webhook 推送。
- 相似论文聚类：
  - 基于 embedding 或关键词进行聚类。
  - 标记热点方向和重复主题。
- Web UI：
  - 查询论文库。
  - 管理订阅主题。
  - 标记已读、收藏、忽略。

## 4. 推荐技术栈

首版建议使用 Python，原因是 XML 解析、定时任务、文件存储和后续 LLM 集成生态成熟。

推荐依赖：

- HTTP 客户端：`httpx` 或 `requests`。
- XML/Atom 解析：`feedparser` 或标准库 `xml.etree.ElementTree`。
- 索引存储：项目内 JSON 文件，例如 `data/index/papers_index.json` 和 `data/index/runs_index.json`。
- 配置：YAML 或 TOML。
- CLI：`argparse`、Typer 或 Click。
- 调度：系统 cron、APScheduler 或简单循环调度。
- 测试：pytest。

建议目录结构：

```text
autoResearchAgent/
  plan.md
  README.md
  pyproject.toml
  config/
    agent_topics.example.yaml
  data/
    index/
      papers_index.json
      runs_index.json
    exports/
    papers/
      llm_agents/
      tool_use_agents/
      planning_reasoning_agents/
      rag_memory_agents/
      multi_agent_systems/
      web_agents/
      software_engineering_agents/
      embodied_robot_agents/
      evaluation_safety_agents/
      workflow_orchestration_agents/
      agentic_rl_agents/
      self_evolving_agents/
      multimodal_agents/
      gui_computer_control_agents/
      agent_protocol_infrastructure/
      agent_security_privacy/
      scientific_discovery_agents/
      healthcare_medical_agents/
      education_tutoring_agents/
      finance_business_agents/
      social_simulation_agents/
      personal_assistant_agents/
  src/
    arxiv_agent/
      __init__.py
      config.py
      arxiv_client.py
      parser.py
      storage.py
      classifier.py
      summarizer.py
      file_store.py
      scheduler.py
      exporter.py
      cli.py
  tests/
    test_query_builder.py
    test_parser.py
    test_storage.py
```

## 5. 核心模块设计

### 5.1 配置模块

职责：

- 读取 YAML/TOML 配置。
- 校验智能体方向配置是否合法。
- 设置请求间隔、分页大小、最大结果数、索引目录、论文文件根目录和导出路径。

示例配置：

```yaml
rate_limit_seconds: 3
page_size: 100
index_path: data/index
paper_store_path: data

topics:
  - name: llm_agents
    storage_dir: llm_agents
    categories:
      - cs.AI
      - cs.CL
    keywords:
      - LLM agent
      - autonomous agent
      - agent
      - tool use
      - retrieval augmented generation
    exclude_keywords:
      - chemical agent
      - biological agent
      - insurance agent
    sort_by: lastUpdatedDate
    sort_order: descending
    max_results: 300
```

### 5.2 arXiv Client

职责：

- 构造 arXiv API 请求。
- 支持字段查询，例如：
  - `cat:cs.AI`
  - `ti:agent`
  - `abs:"retrieval augmented generation"`
  - `au:"author name"`
- 处理分页参数 `start` 和 `max_results`。
- 实现限速、重试和错误处理。
- 设置清晰的 User-Agent，方便服务方识别项目。
- 默认查询模板只围绕智能体 Agent 方向生成，不开放无约束全量搜索。

### 5.3 Parser

职责：

- 解析 Atom XML。
- 标准化字段格式。
- 清理标题和摘要中的多余空白。
- 提取 PDF 链接、abstract 链接和主分类。
- 输出统一的 `Paper` 数据对象。

### 5.4 Storage

职责：

- 初始化项目内 JSON 索引文件。
- 以 arXiv ID 去重。
- 支持 upsert：
  - 新论文插入。
  - 已存在论文按 `updated` 字段刷新。
- 记录所属主题、抓取时间、处理状态。
- 记录论文主方向、命中的其他方向、总结状态和文件存储路径。

建议索引文件：

- `data/index/papers_index.json`：论文去重索引、元数据、分类结果、总结状态和文件路径。
- `data/index/runs_index.json`：每次 Agent 运行记录。
- `data/{agent_direction}/{paper_title}/paper.pdf`：原论文 PDF。
- `data/{agent_direction}/{paper_title}/summary.md`：单篇论文结构化总结。
- `data/{agent_direction}/{paper_title}/metadata.yaml`：单篇论文元数据。
- `data/{agent_direction}/{paper_title}/links.md`：论文链接。

### 5.5 Classifier

职责：

- 根据标题、摘要、分类和关键词判断论文属于哪个 Agent 子方向。
- 为每篇论文选择一个主方向。
- 保存其他命中的辅助方向。
- 当多个方向同时命中时，按照配置优先级选择主方向。
- 对低置信度论文标记为 `needs_review`，避免错误归档。

### 5.6 Summarizer

职责：

- 为每篇论文生成结构化中文总结。
- 输出固定字段：
  - 论文想解决的问题。
  - 论文的难点。
  - 论文解决思路。
  - 论文的解决方式。
  - 简短评价。
- MVP 可先使用基于摘要的规则化提示词或模板。
- 后续可接入 LLM，并支持对 PDF 全文解析后的再总结。
- 对人工修改过的 `summary.md` 做保护，默认不自动覆盖。

### 5.7 File Store

职责：

- 按 Agent 子方向创建论文目录。
- 写入 `paper.pdf`、`summary.md`、`metadata.yaml` 和 `links.md`。
- 生成稳定、可读、避免非法字符的目录名。
- 支持论文主方向移动后更新索引。
- 支持为多方向命中的论文生成引用文件或索引记录。

建议文件命名：

```text
data/{agent_direction}/{paper_title}/
  summary.md
  paper.pdf
  metadata.yaml
  links.md
```

示例：

```text
data/tool_use_agents/toolformer_style_agent/
  summary.md
  paper.pdf
  metadata.yaml
  links.md
```

### 5.8 Scheduler

职责：

- 支持一次性运行。
- 支持定时轮询。
- 避免多个任务并发打爆 arXiv API。
- 记录每个 topic 的上次成功抓取时间。

### 5.9 Exporter

职责：

- 导出新增论文列表。
- 支持 JSON、CSV、Markdown。
- 为后续日报/周报生成提供输入。

## 6. 执行流程

一次运行的主流程：

1. 加载配置文件。
2. 初始化项目内 JSON 索引和运行记录。
3. 遍历 topic。
4. 将 topic 转换成 arXiv `search_query`。
5. 分页请求 arXiv API。
6. 每次请求后等待至少 3 秒。
7. 解析 Atom 响应。
8. 判断论文是否属于智能体 Agent 方向，过滤明显无关文章。
9. 对论文进行 Agent 子方向分类，确定主方向和辅助方向。
10. 对论文按 arXiv ID 去重并写入 JSON 索引。
11. 生成或更新论文结构化总结。
12. 按主方向写入本地论文目录。
13. 记录新增、更新、跳过、失败数量。
14. 导出本次新增论文摘要。
15. 输出运行报告。

## 7. 错误处理与可靠性

需要覆盖的场景：

- 网络超时。
- HTTP 非 200。
- arXiv API 返回错误 Atom。
- XML 解析失败。
- JSON 索引写入失败。
- 配置错误。
- 单个 topic 失败不影响其他 topic。
- 论文分类置信度过低。
- 总结生成失败。
- 文件落盘失败。

建议策略：

- 对 429、5xx、连接错误做指数退避重试。
- 对 400 等请求错误直接记录并跳过。
- 每次运行写入 `data/index/runs_index.json`，方便追踪失败原因。
- 日志分级输出：INFO、WARNING、ERROR。
- 总结生成失败不应影响论文元数据写入索引，可标记为 `summary_failed` 后重试。
- 文件写入失败应保留 JSON 索引记录，并标记异常状态。

## 8. 去重与增量策略

基础策略：

- 使用 canonical arXiv ID 作为唯一键。
- 同一论文不同版本记录在同一主记录中。
- 当 `updated` 时间晚于 JSON 索引记录时更新元数据。
- 论文文件目录使用不带版本号的 canonical arXiv ID，版本变化记录在 `metadata.yaml` 和 `papers_index.json` 中。
- 人工编辑过的 `summary.md` 不自动覆盖，只生成 `summary.generated.md` 供对比。

增量策略：

- 对每日/周期任务使用 `sortBy=lastUpdatedDate&sortOrder=descending`。
- 每个 topic 保存最近成功处理的 `updated` 时间。
- 拉取时遇到旧论文可提前停止，但仍需考虑分页和跨主题命中。

## 9. 测试计划

单元测试：

- 查询构造是否正确编码。
- Atom XML 是否正确解析。
- 空结果、错误结果、缺失字段是否能处理。
- JSON 索引 upsert 是否正确去重。
- Agent 方向分类是否符合预期。
- 非 Agent 语境文章是否被排除。
- `summary.md` 是否包含固定结构字段。
- 文件目录和文件名是否合法、稳定。

集成测试：

- 使用录制的 arXiv API 响应 fixture，避免测试频繁访问外网。
- 验证一次完整运行能写入 JSON 索引并导出 Markdown。
- 验证一次完整运行能按方向创建论文文件夹，并生成 `metadata.yaml` 和 `summary.md`。

人工验收：

- 配置一个小 topic，例如 `cat:cs.AI AND all:agent`。
- 限制 `max_results=10`。
- 运行后确认 JSON 索引、方向文件夹、`metadata.yaml`、`summary.md`、导出文件和日志均符合预期。

## 10. 里程碑

### Milestone 1：项目骨架

- 创建 Python 包结构。
- 添加配置示例。
- 添加 CLI 入口。
- 添加 README。

### Milestone 2：API 获取与解析

- 实现 query builder。
- 实现 arXiv client。
- 实现 Atom parser。
- 将默认查询范围限制在 Agent 方向。
- 使用 fixture 添加 parser 测试。

### Milestone 3：Agent 分类、总结与文件存储

- 实现 Agent 子方向分类器。
- 实现结构化论文总结生成。
- 实现按方向和论文名落盘的 File Store。
- 生成 `paper.pdf`、`summary.md`、`metadata.yaml` 和 `links.md`。

### Milestone 4：文件索引与增量

- 设计并初始化 JSON 索引文件。
- 实现 paper upsert。
- 实现 topic 命中记录。
- 实现总结状态和文件路径记录。
- 添加去重和更新测试。

### Milestone 5：完整 Agent 运行

- 串联配置、client、parser、storage。
- 输出运行摘要。
- 支持 Markdown/JSON 导出。

### Milestone 6：调度与报告

- 添加定时运行能力。
- 添加日报/周报导出。
- 预留 LLM 摘要接口。

## 11. 优先级建议

第一阶段做 Agent 方向论文的元数据采集、PDF 保存、方向分类、本地文件归档和基于摘要的结构化总结；全文解析和 LLM 深度总结后续再扩展。

建议第一版交付标准：

- 能通过一个配置文件抓取多个 Agent 子方向 topic。
- 能过滤明显非 Agent 方向文章。
- 能稳定写入项目内 JSON 索引。
- 重复运行不会产生重复论文。
- 每篇新增论文都有 `metadata.yaml` 和 `summary.md`。
- 每篇新增论文都有原论文 `paper.pdf`。
- 论文能按 `data/{论文分类}/{论文名}/` 存储到对应文件夹。
- 日志能清楚显示新增、更新、跳过、失败数量。
- 请求频率符合 arXiv API Terms of Use。

## 12. 待确认问题

- 是否需要调整默认 Agent 子方向 taxonomy 和关键词？
- 是否需要对已保存 PDF 做全文解析和增强总结？
- 输出形式优先是项目文件夹、Markdown 报告，还是 Web UI？
- 论文总结第一版使用基于摘要的模板生成，还是直接接入 LLM？
- 运行环境是本机 cron、服务器常驻进程，还是容器化部署？
