# autoResearchAgent

一个聚焦智能体 Agent 方向的 arXiv 论文自动采集 Agent。

首版能力：

- 只检索智能体 Agent 方向论文。
- 使用 arXiv 官方 API 获取论文元数据。
- 按 Agent 子方向分类归档。
- 基于 arXiv 标题和摘要为每篇论文生成结构化中文总结。
- 为每篇论文生成规则化质量评审，写入 `review.md` 和索引中的 `quality_score` / `quality_tier`。
- 不使用 SQLite，直接在项目文件夹下用 JSON 索引去重和记录运行状态。
- 在本地按 `data/论文分类/论文名/` 生成论文文件夹。
- 默认下载原论文 PDF，和 `summary.md` 放在同一个论文文件夹下。
- 下载前会检索本地已有论文和 PDF，避免同一 arXiv 论文重复下载。

## 快速开始

建议先用示例 TOML 配置运行，因为它不依赖额外 YAML 库。

```bash
python -m venv .venv
. .venv/bin/activate
pip install -e .
arxiv-agent init-store --config config/agent_topics.example.toml
arxiv-agent run --config config/agent_topics.example.toml --max-results 10
```

运行后会生成：

```text
data/
  index/
    papers_index.json
    runs_index.json
  exports/
  llm_agents/
    paper_title/
      paper.pdf
      summary.md
      review.md
  software_engineering_agents/
    paper_title/
      paper.pdf
      summary.md
      review.md
```

每篇论文目录包含：

```text
paper.pdf
summary.md
review.md
metadata.yaml
links.md
```

每个方向目录还会自动生成一个分类汇总：

```text
data/
  software_engineering_agents/
    summary.md
    paper_title/
      paper.pdf
      summary.md
```

方向级 `summary.md` 会汇总该方向下每一篇论文的单篇总结。

## 当前 Agent 方向

默认配置已扩展为 22 个方向：

```text
llm_agents
tool_use_agents
planning_reasoning_agents
rag_memory_agents
multi_agent_systems
web_agents
software_engineering_agents
embodied_robot_agents
evaluation_safety_agents
workflow_orchestration_agents
agentic_rl_agents
self_evolving_agents
multimodal_agents
gui_computer_control_agents
agent_protocol_infrastructure
agent_security_privacy
scientific_discovery_agents
healthcare_medical_agents
education_tutoring_agents
finance_business_agents
social_simulation_agents
personal_assistant_agents
```

新增方向侧重近期 Agent 研究中增长较快的主题，包括自进化智能体、Agentic RL、电脑控制、多模态、Agent 协议、科研发现和垂直行业智能体。完整关键词和 arXiv 分类见 `config/agent_topics.example.toml`。

## 常用命令

初始化项目内文件存储：

```bash
arxiv-agent init-store --config config/agent_topics.example.toml
```

抓取每个 topic 最多 10 篇：

```bash
arxiv-agent run --config config/agent_topics.example.toml --max-results 10
```

只运行某个方向：

```bash
arxiv-agent run --config config/agent_topics.example.toml --topic tool_use_agents --max-results 20
```

只抓取最近 3 天内发布或更新的论文：

```bash
arxiv-agent run --config config/agent_topics.example.toml --days 3 --max-results 5
```

慢速检索近一年论文：

```bash
arxiv-agent run --config config/agent_topics.example.toml --days 365 --max-results 80 --page-size 20 --rate-limit-seconds 8
```

更保守的分批检索方式，一次只跑一个方向的小批次，并在失败后写入冷却状态：

```bash
arxiv-agent batch-run --config config/agent_topics.example.toml --days 365 --batch-size 2 --page-size 2 --rate-limit-seconds 300 --cooldown-seconds 21600 --success-cooldown-seconds 300
```

命令会读取 `data/index/slow_batch_state.json`。如果上一次批次触发了限流，冷却结束前不会再次请求 arXiv；即使上一次成功，也会默认等待 300 秒再允许下一批开始。

导出最近论文：

```bash
arxiv-agent export --config config/agent_topics.example.toml --limit 30
```

采集近 90 天 CCF A 期刊中与 Agent 相关的已发表论文：

```bash
arxiv-agent ccf-journal-run --config config/agent_topics.example.toml --ccf-config config/ccf_a_journals.toml --days 90
```

将已有 arXiv 论文与 CCF A 期刊正式发表版本做匹配：

```bash
arxiv-agent ccf-match-run --config config/agent_topics.example.toml --ccf-config config/ccf_a_journals.toml --lookback-years 2 --batch-size 250
```

每天自动执行的 CCF A 采集入口：

```bash
python daily_ccf_collect.py
```

将当天日报转成 PDF 并通过邮箱发送：

```bash
python scripts/send_daily_report.py --date 20260509
```

只生成 PDF、不发邮件：

```bash
python scripts/send_daily_report.py --date 20260509 --dry-run
```

## 合规说明

项目默认使用 arXiv 官方 API，并在请求之间保持至少 3 秒间隔。当前版本会保存原论文 PDF 到本地论文文件夹；请确认用途和分发方式符合 arXiv 及论文许可要求，不要将批量 PDF 作为公开服务二次分发。

## 总结方式

默认示例配置不需要你提供任何 LLM/API key。`summary.md` 是根据 arXiv 返回的标题、摘要、分类和关键词生成的保守总结，适合作为初筛。

质量评审由 `review.md` 承载，当前使用规则评分器综合 Agent 相关性、方法信号、实验/benchmark/baseline 信号、可复现性、外部接收或 DOI 信号、新颖性，以及弱相关/证据不足惩罚。评分分为：

```text
S: 优先精读
A: 推荐阅读
B: 可以略读
C: 仅归档，除非方向高度相关
```

如果本机可用 `pdftotext`，系统会在 PDF 下载后尝试抽取全文文本辅助质量评分；否则会退回到标题、摘要、分类、comment 等元数据。

在 `config/agent_topics_careful.toml` 中已开启两阶段模型复评：规则评分器先筛一遍，只有规则 S/A 或 CCF A 论文会调用千问复评。千问复评结果会写入 `review.md` 的“千问复评”部分，并同步保存到索引中的 `quality.llm_review`。

### 千问模型配置

项目支持从本地环境文件读取千问/DashScope 配置，密钥不要写入代码。推荐在项目根目录创建 `.env`：

```bash
DASHSCOPE_API_KEY=你的 DashScope API Key
QWEN_MODEL=qwen-plus
QWEN_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
```

`.env` 已加入 `.gitignore`，不会随代码提交。可以用下面的命令检查本地配置是否能被读取；该命令不会调用模型，也不会打印密钥：

```bash
PYTHONPATH=src python -m arxiv_agent.cli check-qwen-config
```

模型复评由采集配置控制：

```toml
llm_review_enabled = true
llm_review_max_chars = 30000
```

### 邮件推送配置

日报邮件通过 SMTP 发送，推荐使用邮箱授权码，不要使用登录密码。QQ 邮箱配置示例：

```bash
SMTP_HOST=smtp.qq.com
SMTP_PORT=465
SMTP_USER=你的QQ邮箱@qq.com
SMTP_PASSWORD=QQ邮箱授权码
SMTP_FROM=你的QQ邮箱@qq.com
SMTP_TO=收件邮箱1,收件邮箱2
SMTP_SSL=true
```

发送脚本会把 `YYYYMMDD_summary.md` 和当天存在的 `YYYYMMDD_ccf_a_summary.md` 转成 PDF，保存到 `data/exports/email_reports/` 后作为附件发送。

## CCF A 已发表论文

项目额外维护 `config/ccf_a_journals.toml`，按 CCF 推荐国际学术刊物目录（2022 版）列出全量 A 类国际期刊，并使用 OpenAlex source id 做每日滚动采集。采集流程只保留 Agent 相关论文，不把所有 CCF A 论文无差别写入主库。

CCF A 论文会补充 `publication` 信息，包括期刊、CCF 等级、发表日期、DOI、OpenAlex ID、正式发表链接和匹配方式。若某篇历史 arXiv 论文后来被匹配到 CCF A 正式发表版本，系统会更新原记录而不是新建重复目录，并重新生成 `review.md`。

每天 11:00 的 CCF A 采集还会把当日新发表或新匹配的 CCF A 论文合并回当天的普通日报 `YYYYMMDD_summary.md`，并在条目中标记“正式发表时间”和检测时间。

付费墙论文默认不下载 PDF；只有 OpenAlex 提供开放 PDF 时才保存 `paper.pdf`。无开放 PDF 时会保存 DOI、出版社链接和 OpenAlex 元数据链接。
