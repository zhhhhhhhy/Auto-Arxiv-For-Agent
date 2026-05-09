from __future__ import annotations

import re

from .models import Classification, Paper, PaperSummary


DIRECTION_DIFFICULTIES = {
    "llm_agents": "难点在于让大语言模型从单轮生成转向稳定的多步骤行动，包括任务分解、状态跟踪、错误恢复和与外部环境交互。",
    "tool_use_agents": "难点在于工具选择、参数生成、调用时机、调用失败后的恢复，以及如何让模型把工具反馈可靠地纳入后续决策。",
    "planning_reasoning_agents": "难点在于长程任务规划和推理链控制，模型既要拆解目标，也要在中间结果不确定时持续修正计划。",
    "rag_memory_agents": "难点在于检索内容的选择、长期记忆的维护、上下文压缩，以及避免无关或过时信息干扰智能体决策。",
    "multi_agent_systems": "难点在于多个智能体之间的协作、通信、角色分工和冲突处理，系统还需要控制协作成本和错误传播。",
    "web_agents": "难点在于网页或 GUI 环境状态复杂、动作空间大、反馈延迟明显，并且真实页面经常变化。",
    "software_engineering_agents": "难点在于代码库上下文长、依赖关系复杂、测试反馈稀疏，智能体需要在修改代码时保持行为一致性。",
    "embodied_robot_agents": "难点在于感知、语言理解和动作控制需要在真实或仿真环境中闭环协同，环境噪声和安全约束更强。",
    "evaluation_safety_agents": "难点在于智能体行为具有长程和开放性，评测需要覆盖可靠性、安全性、可控性和复杂任务成功率。",
    "workflow_orchestration_agents": "难点在于把多个模型、工具、数据源和人工反馈组织成稳定流程，同时控制状态传递、失败恢复、成本和可观测性。",
    "agentic_rl_agents": "难点在于长程交互轨迹的奖励设计、探索效率、信用分配和训练稳定性，智能体还需要避免为了奖励而学到不可控行为。",
    "self_evolving_agents": "难点在于让智能体从经验中持续改进，同时避免灾难性遗忘、错误经验累积、能力漂移和安全边界失控。",
    "multimodal_agents": "难点在于跨文本、图像、视频、音频和界面状态进行一致理解，并把多模态感知转化为可靠行动。",
    "gui_computer_control_agents": "难点在于屏幕状态变化快、控件语义不稳定、动作粒度细，并且真实桌面或移动环境容易出现不可逆操作。",
    "agent_protocol_infrastructure": "难点在于协议互操作、身份与权限边界、工具发现、上下文传递和跨系统调用的可靠性与可审计性。",
    "agent_security_privacy": "难点在于智能体拥有工具和数据访问权后，攻击面扩展到提示注入、工具劫持、越权调用、隐私泄露和多步攻击链。",
    "scientific_discovery_agents": "难点在于科研任务需要严谨证据、假设生成、实验设计、文献理解和结果复核，错误结论的代价较高。",
    "healthcare_medical_agents": "难点在于医疗场景对事实性、安全性、隐私和责任边界要求极高，智能体还需要处理复杂临床上下文。",
    "education_tutoring_agents": "难点在于教学智能体需要适配学习者状态、提供可解释反馈，并避免给出错误知识或不合适的学习路径。",
    "finance_business_agents": "难点在于金融和业务环境数据噪声大、时效性强、风险约束多，智能体决策需要可解释、可审计且合规。",
    "social_simulation_agents": "难点在于多角色行为、社会互动和群体动态难以校准，仿真结果容易受到提示、角色设定和评估方式影响。",
    "personal_assistant_agents": "难点在于个人助理需要长期理解用户偏好和上下文，同时妥善处理隐私、授权、主动性和错误恢复。",
}

DIRECTION_LABELS = {
    "llm_agents": "大语言模型智能体",
    "tool_use_agents": "工具调用智能体",
    "planning_reasoning_agents": "规划与推理智能体",
    "rag_memory_agents": "检索增强与记忆智能体",
    "multi_agent_systems": "多智能体系统",
    "web_agents": "网页与 GUI 智能体",
    "software_engineering_agents": "软件工程智能体",
    "embodied_robot_agents": "具身与机器人智能体",
    "evaluation_safety_agents": "智能体评测与安全",
    "workflow_orchestration_agents": "工作流编排智能体",
    "agentic_rl_agents": "强化学习与训练智能体",
    "self_evolving_agents": "自进化智能体",
    "multimodal_agents": "多模态智能体",
    "gui_computer_control_agents": "GUI 与电脑控制智能体",
    "agent_protocol_infrastructure": "智能体协议与基础设施",
    "agent_security_privacy": "智能体安全与隐私",
    "scientific_discovery_agents": "科研发现智能体",
    "healthcare_medical_agents": "医疗健康智能体",
    "education_tutoring_agents": "教育与辅导智能体",
    "finance_business_agents": "金融与商业智能体",
    "social_simulation_agents": "社会仿真智能体",
    "personal_assistant_agents": "个人助理智能体",
}

DIRECTION_PROBLEMS = {
    "llm_agents": "让大语言模型从被动回答问题扩展为能够持续感知、规划、调用工具并完成任务的智能体系统。",
    "tool_use_agents": "提升智能体选择工具、调用工具、理解工具反馈并继续执行任务的能力。",
    "planning_reasoning_agents": "提升智能体在复杂任务中的规划、分解、推理和逐步修正能力。",
    "rag_memory_agents": "让智能体更好地利用外部知识、检索结果和长期记忆来完成持续性任务。",
    "multi_agent_systems": "研究多个智能体如何协作、通信、分工，并在不完全信息或复杂环境中完成任务。",
    "web_agents": "让智能体能够理解网页或图形界面状态，并安全、可靠地执行交互操作。",
    "software_engineering_agents": "提升智能体在代码库理解、环境构建、工具调用、程序修改和测试反馈利用方面的能力。",
    "embodied_robot_agents": "提升智能体在真实或仿真环境中的感知、语言理解、动作生成和闭环控制能力。",
    "evaluation_safety_agents": "评估和提升智能体在长程任务中的可靠性、安全性、可控性和鲁棒性。",
    "workflow_orchestration_agents": "研究如何把模型、工具、任务状态和反馈机制组织成可复用、可观测、可恢复的智能体工作流。",
    "agentic_rl_agents": "研究如何用强化学习、奖励建模或轨迹优化提升智能体的多轮任务执行能力。",
    "self_evolving_agents": "研究智能体如何基于交互经验、反馈和环境变化持续自我改进。",
    "multimodal_agents": "研究智能体如何融合文本、图像、视频、音频或界面信息并据此完成任务。",
    "gui_computer_control_agents": "研究智能体如何理解屏幕和应用界面，并在电脑、移动端或操作系统环境中执行任务。",
    "agent_protocol_infrastructure": "研究智能体协议、运行时、中间件、工具发现和跨系统互操作基础设施。",
    "agent_security_privacy": "研究智能体在工具调用、数据访问、多步执行和跨系统协作中的安全、隐私和防护问题。",
    "scientific_discovery_agents": "研究智能体如何辅助或自动完成文献分析、假设生成、实验设计、科研推理和发现流程。",
    "healthcare_medical_agents": "研究智能体如何支持医疗问答、临床推理、诊断辅助、患者交互和医疗工作流。",
    "education_tutoring_agents": "研究智能体如何进行个性化教学、学习诊断、反馈生成和教育场景中的协作支持。",
    "finance_business_agents": "研究智能体如何进行金融分析、交易辅助、风险评估、业务流程自动化和决策支持。",
    "social_simulation_agents": "研究智能体如何模拟个体、群体、组织或社会互动，并用仿真支持行为分析。",
    "personal_assistant_agents": "研究智能体如何作为长期个人助理理解用户偏好、管理任务并主动提供支持。",
}

SIGNAL_PATTERNS = [
    ("benchmark", ["benchmark", "evaluation", "evaluate", "eval"], "构建或使用评测基准来衡量智能体能力。"),
    ("dataset", ["dataset", "data", "trajectories"], "构造或利用数据集、交互轨迹或任务样本来支撑训练与评测。"),
    ("training", ["train", "training", "distillation", "fine-tuning", "reinforcement learning"], "通过训练、蒸馏、强化学习或参数更新来提升模型行为。"),
    ("tool", ["tool", "api", "function calling"], "围绕工具调用、外部 API 或执行环境交互设计方法。"),
    ("memory", ["memory", "retrieval", "knowledge", "rag"], "引入检索、知识状态或记忆机制来支撑长期任务。"),
    ("multi_agent", ["multi-agent", "multi agent", "collaboration", "coordination", "communication"], "关注多智能体协作、通信或协调机制。"),
    ("web_gui", ["web", "gui", "browser", "screenshot"], "面向网页、浏览器、截图或 GUI 环境中的智能体交互。"),
    ("robot", ["robot", "embodied", "vision-language-action", "vla", "manipulation"], "面向具身智能、机器人控制或视觉-语言-动作策略。"),
    ("safety", ["safety", "reliability", "robust", "prompt injection", "permission"], "关注智能体安全、可靠性、权限控制或攻击防护。"),
    ("planning", ["planning", "reasoning", "chain-of-thought", "cot", "decomposition"], "强调规划、推理、任务分解或步骤级控制。"),
    ("workflow", ["workflow", "orchestration", "compound ai", "framework", "architecture"], "关注智能体工作流、系统编排、架构设计或运行框架。"),
    ("agentic_rl", ["agentic reinforcement learning", "reward model", "policy optimization", "trajectory", "self-play"], "通过强化学习、奖励建模、轨迹优化或自博弈改进智能体行为。"),
    ("self_evolving", ["self-evolving", "self evolving", "self-improving", "lifelong", "continual learning"], "关注智能体自进化、持续学习、经验积累或自我改进机制。"),
    ("multimodal", ["multimodal", "vision language", "visual", "video", "audio", "vlm", "lvlm"], "融合图像、视频、音频或界面等多模态信息来支撑智能体行动。"),
    ("gui_computer", ["gui", "ui", "screen", "desktop", "mobile ui", "computer use", "operating system"], "面向屏幕、桌面、移动端或操作系统中的 GUI/电脑控制任务。"),
    ("protocol", ["model context protocol", "mcp", "protocol", "interoperability", "runtime", "middleware"], "围绕智能体协议、运行时、中间件或互操作基础设施展开。"),
    ("privacy", ["privacy", "confidential", "authorization", "access control", "sandbox", "zero trust"], "关注隐私保护、授权边界、访问控制、沙箱或零信任机制。"),
    ("science", ["scientific", "research", "hypothesis", "experiment", "laboratory", "literature review"], "面向科研发现、文献理解、假设生成或实验设计流程。"),
    ("medical", ["medical", "healthcare", "clinical", "diagnosis", "biomedical", "patient"], "面向医疗健康、临床推理、诊断辅助或患者交互场景。"),
    ("education", ["education", "tutoring", "teacher", "student", "pedagogical", "teaching"], "面向教育辅导、学习反馈、教学支持或个性化学习场景。"),
    ("finance", ["finance", "financial", "trading", "investment", "market", "portfolio", "business"], "面向金融分析、交易、投资组合、市场研究或业务决策场景。"),
    ("social_simulation", ["social simulation", "generative agent", "agent society", "persona", "role-playing"], "关注社会仿真、角色建模、群体互动或人机社会行为。"),
    ("personal_assistant", ["personal assistant", "personalized", "calendar", "email", "productivity", "proactive assistant"], "面向个人助理、长期偏好建模、日程邮件或主动任务支持。"),
]


class MetadataSummarizer:
    """Generate a conservative summary from title, abstract and metadata."""

    def summarize(self, paper: Paper, classification: Classification) -> PaperSummary:
        direction = classification.primary_direction or "agent"
        direction_label = DIRECTION_LABELS.get(direction, "智能体")
        problem_focus = DIRECTION_PROBLEMS.get(
            direction,
            "研究智能体在开放环境中的任务执行、反馈利用和行为改进问题。",
        )
        signals = _detect_signals(paper)
        signal_text = _format_signals(signals)
        confidence_note = (
            "由于当前总结仅基于 arXiv 元数据和摘要，细节仍需结合 PDF 全文复核。"
            if paper.abstract
            else "摘要信息不足，需阅读全文确认。"
        )

        problem = (
            f"这篇论文属于“{direction_label}”方向，主要关注：{problem_focus}"
            f"从标题、分类和摘要线索看，论文重点涉及{signal_text}。{confidence_note}"
        )
        difficulty = DIRECTION_DIFFICULTIES.get(
            direction,
            "难点在于智能体任务通常具有开放环境、长程决策、反馈不确定和错误累积等特征，需要系统同时处理推理、行动和评估。",
        )
        if classification.needs_review:
            difficulty += " 当前分类置信度较低，需要人工复核该论文是否真正属于 Agent 方向。"

        approach = (
            f"论文的解决思路是围绕“{direction_label}”场景建立一个更可执行或更可评估的智能体方案，"
            f"并通过{signal_text}来支撑核心目标。该归纳来自论文摘要中的方法、任务和实验线索，"
            "不直接替代全文阅读。"
        )
        method = (
            "论文的解决方式可概括为：先明确智能体任务或环境约束，再设计相应的模型、系统、数据、工具或评测流程，"
            f"最后通过实验或案例验证其效果。当前可识别的实现线索包括：{signal_text}。"
        )

        keywords = "、".join(classification.matched_keywords[:6]) or "Agent 相关关键词"
        short_review = (
            f"该论文被归入“{direction_label}”方向，命中关键词包括：{keywords}。"
            "建议后续结合全文检查方法细节、实验设置和可复现性。"
        )
        return PaperSummary(
            problem=problem,
            difficulty=difficulty,
            approach=approach,
            method=method,
            short_review=short_review,
            source="metadata",
        )


def render_summary_markdown(
    paper: Paper,
    classification: Classification,
    summary: PaperSummary,
) -> str:
    authors = "、".join(paper.authors) if paper.authors else "未知"
    categories = "、".join(paper.categories) if paper.categories else "未知"
    keywords = "、".join(classification.matched_keywords) or "未知"
    source_label = _source_label(paper)
    return "\n".join(
        [
            f"# {paper.title}",
            "",
            "## 基本信息",
            "",
            f"- 论文ID: {paper.arxiv_id}",
            f"- 来源: {source_label}",
            f"- 发布时间: {paper.published or '未知'}",
            f"- 更新时间: {paper.updated or '未知'}",
            f"- 作者: {authors}",
            f"- 分类: {categories}",
            f"- PDF: {paper.pdf_url or '未知'}",
            f"- 论文页面: {paper.abstract_url or paper.published_version_url or '未知'}",
            f"- 发表期刊: {paper.venue_name or paper.journal_ref or '未知'}",
            f"- CCF 等级: {paper.ccf_tier or '未知'}",
            f"- 主要方向: {classification.primary_direction or '待复核'}",
            f"- 命中关键词: {keywords}",
            "",
            "## 论文想解决的问题",
            "",
            summary.problem,
            "",
            "## 论文的难点",
            "",
            summary.difficulty,
            "",
            "## 论文解决思路",
            "",
            summary.approach,
            "",
            "## 论文的解决方式",
            "",
            summary.method,
            "",
            "## 简短评价",
            "",
            summary.short_review,
            "",
        ]
    )


def _source_label(paper: Paper) -> str:
    if paper.source == "arxiv":
        return "arXiv"
    if paper.source == "openalex":
        return f"OpenAlex（{paper.source_id or '未知'}）"
    return paper.source or "未知"


def _sentences(text: str) -> list[str]:
    clean = re.sub(r"\s+", " ", text).strip()
    if not clean:
        return []
    parts = re.split(r"(?<=[.!?])\s+", clean)
    return [part.strip() for part in parts if part.strip()]


def _find_sentence(sentences: list[str], markers: list[str]) -> str | None:
    for sentence in sentences:
        lower = sentence.lower()
        if any(marker in lower for marker in markers):
            return sentence
    return None


def _compact(text: str, limit: int) -> str:
    clean = re.sub(r"\s+", " ", text).strip()
    if len(clean) <= limit:
        return clean
    return clean[: limit - 3].rstrip() + "..."


def _detect_signals(paper: Paper) -> list[str]:
    text = _normalize(" ".join([paper.title, paper.abstract, " ".join(paper.categories)]))
    signals: list[str] = []
    for _name, markers, description in SIGNAL_PATTERNS:
        if any(_normalize(marker) in text for marker in markers):
            signals.append(description)
    return signals


def _format_signals(signals: list[str]) -> str:
    if not signals:
        return "智能体任务建模、方法设计和实验验证等方面"
    cleaned = [_strip_sentence_end(signal) for signal in signals]
    if len(signals) == 1:
        return cleaned[0]
    return "；".join(cleaned[:4])


def _normalize(value: str) -> str:
    return re.sub(r"\s+", " ", value.lower()).strip()


def _strip_sentence_end(value: str) -> str:
    return value.rstrip("。.!！；; ")
