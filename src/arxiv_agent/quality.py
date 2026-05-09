from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

from .models import Classification, Paper, PaperSummary, QualityReview


BROAD_MATCHES = {
    "agent",
    "agents",
    "agentic",
    "ai agent",
    "autonomous agent",
    "llm agent",
    "language agent",
}

AGENT_RELEVANCE_MARKERS = [
    "agent",
    "agentic",
    "multi agent",
    "multi-agent",
    "tool use",
    "tool-using",
    "computer use",
    "web agent",
    "gui agent",
    "workflow",
    "planning",
    "autonomous",
]

METHOD_MARKERS = [
    "we propose",
    "propose",
    "introduce",
    "framework",
    "system",
    "architecture",
    "algorithm",
    "method",
    "pipeline",
    "training",
    "optimization",
    "implementation",
]

EVALUATION_MARKERS = [
    "experiment",
    "experimental",
    "evaluation",
    "evaluate",
    "benchmark",
    "baseline",
    "ablation",
    "result",
    "performance",
    "human evaluation",
    "case study",
    "comparison",
]

REPRODUCIBILITY_MARKERS = [
    "github",
    "code",
    "open source",
    "open-source",
    "dataset",
    "data release",
    "implementation details",
    "appendix",
    "supplementary",
    "available at",
    "released",
]

EXTERNAL_SIGNAL_MARKERS = [
    "accepted",
    "conference",
    "workshop",
    "oral",
    "spotlight",
    "neurips",
    "iclr",
    "icml",
    "acl",
    "emnlp",
    "cvpr",
    "aaai",
    "ijcai",
    "iros",
    "icra",
    "rss",
]

NOVELTY_MARKERS = [
    "novel",
    "new",
    "first",
    "introduce",
    "propose",
    "challenge",
    "benchmark",
    "state-of-the-art",
    "sota",
]

UNRELATED_AGENT_MARKERS = [
    "chemical agent",
    "contrast agent",
    "therapeutic agent",
    "antimicrobial agent",
    "pathogenic agent",
    "oxidizing agent",
    "reducing agent",
]


class QualityReviewer:
    """Score paper quality with conservative metadata and optional PDF-text signals."""

    def review(
        self,
        paper: Paper,
        classification: Classification,
        summary: PaperSummary,
        full_text: str | None = None,
    ) -> QualityReview:
        metadata_text = _paper_metadata_text(paper)
        pdf_text = _normalize(full_text or "")
        combined_text = _normalize(" ".join([metadata_text, pdf_text[:120_000]]))
        reasons: list[str] = []
        concerns: list[str] = []

        relevance = _score_relevance(paper, classification, combined_text, reasons, concerns)
        method = _score_marker_dimension(
            combined_text,
            METHOD_MARKERS,
            maximum=25.0,
            reason="方法或系统设计信号较明确",
            concern="方法细节信号偏弱，需要阅读全文确认贡献是否扎实",
            reasons=reasons,
            concerns=concerns,
        )
        evaluation = _score_marker_dimension(
            combined_text,
            EVALUATION_MARKERS,
            maximum=15.0,
            reason="包含实验、评测、基准或对比信号",
            concern="实验、评测或 baseline 信号不足",
            reasons=reasons,
            concerns=concerns,
        )
        reproducibility = _score_marker_dimension(
            combined_text,
            REPRODUCIBILITY_MARKERS,
            maximum=10.0,
            reason="包含代码、数据、附录或实现细节等可复现信号",
            concern="暂未看到明显代码、数据或实现细节信号",
            reasons=reasons,
            concerns=concerns,
        )
        external_signal = _score_external_signal(paper, combined_text, reasons)
        novelty = _score_marker_dimension(
            combined_text,
            NOVELTY_MARKERS,
            maximum=5.0,
            reason="摘要或正文中有新颖性/新基准/新方法信号",
            concern="新颖性信号不强",
            reasons=reasons,
            concerns=concerns,
            add_concern=False,
        )
        penalty = _score_penalty(paper, classification, combined_text, concerns)

        raw_score = relevance + method + evaluation + reproducibility + external_signal + novelty - penalty
        score = round(max(0.0, min(100.0, raw_score)), 1)
        tier = _tier_for_score(score)
        recommendation = _recommendation_for_tier(tier)
        evidence_source = "metadata+pdf_text" if len(pdf_text) >= 1000 else "metadata"

        dimension_scores = {
            "relevance": round(relevance, 1),
            "method": round(method, 1),
            "evaluation": round(evaluation, 1),
            "reproducibility": round(reproducibility, 1),
            "external_signal": round(external_signal, 1),
            "novelty": round(novelty, 1),
            "penalty": round(penalty, 1),
        }

        if summary.source != "metadata":
            reasons.append(f"总结来源为 {summary.source}")
        if not reasons:
            reasons.append("基础元数据完整，但未发现强质量信号")

        return QualityReview(
            score=score,
            tier=tier,
            recommendation=recommendation,
            reasons=_dedupe(reasons)[:8],
            concerns=_dedupe(concerns)[:6],
            evidence_source=evidence_source,
            dimension_scores=dimension_scores,
        )


def extract_pdf_text(pdf_path: str | Path | None, max_chars: int = 120_000) -> str:
    if not pdf_path:
        return ""
    path = Path(pdf_path)
    if not path.exists() or path.stat().st_size == 0:
        return ""
    tool = shutil.which("pdftotext")
    if tool is None:
        return ""
    try:
        result = subprocess.run(
            [tool, "-enc", "UTF-8", "-layout", str(path), "-"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return ""
    if result.returncode != 0:
        return ""
    return result.stdout[:max_chars]


def render_quality_review_markdown(
    paper: Paper,
    classification: Classification,
    review: QualityReview,
) -> str:
    reasons = review.reasons or ["暂无明确加分理由。"]
    concerns = review.concerns or ["暂无明显风险信号。"]
    dimensions = review.dimension_scores
    lines = [
        f"# {paper.title}",
        "",
        "## 质量评审",
        "",
        f"- arXiv ID: {paper.arxiv_id}",
        f"- 主要方向: {classification.primary_direction or '待复核'}",
        f"- 质量等级: {review.tier}",
        f"- 质量分: {review.score:.1f}/100",
        f"- 推荐动作: {review.recommendation}",
        f"- 证据来源: {review.evidence_source}",
        "",
        "## 分项得分",
        "",
        f"- 相关性: {dimensions.get('relevance', 0.0):.1f}/35",
        f"- 方法扎实度: {dimensions.get('method', 0.0):.1f}/25",
        f"- 实验评测: {dimensions.get('evaluation', 0.0):.1f}/15",
        f"- 可复现性: {dimensions.get('reproducibility', 0.0):.1f}/10",
        f"- 外部信号: {dimensions.get('external_signal', 0.0):.1f}/10",
        f"- 新颖性: {dimensions.get('novelty', 0.0):.1f}/5",
        f"- 扣分: {dimensions.get('penalty', 0.0):.1f}",
        "",
        "## 加分理由",
        "",
        *[f"- {reason}" for reason in reasons],
        "",
        "## 主要顾虑",
        "",
        *[f"- {concern}" for concern in concerns],
        "",
    ]
    if review.llm_review:
        lines.extend(_render_llm_review(review.llm_review))
    return "\n".join(lines)


def _render_llm_review(payload: dict[str, object]) -> list[str]:
    if payload.get("status") == "failed":
        return [
            "## 千问复评",
            "",
            f"- 状态: 失败",
            f"- 模型: {payload.get('model') or '未知'}",
            f"- 错误: {payload.get('error') or '未知'}",
            "",
        ]
    strengths = payload.get("strengths") if isinstance(payload.get("strengths"), list) else []
    weaknesses = payload.get("weaknesses") if isinstance(payload.get("weaknesses"), list) else []
    lines = [
        "## 千问复评",
        "",
        f"- 模型: {payload.get('model') or '未知'}",
        f"- 复评分数: {payload.get('score') or '未知'}",
        f"- 复评等级: {payload.get('tier') or '未知'}",
        f"- 推荐动作: {payload.get('recommendation') or '未知'}",
        f"- 复评时间: {payload.get('reviewed_at') or '未知'}",
        "",
        "### 贡献判断",
        "",
        str(payload.get("contribution") or "暂无。"),
        "",
        "### 方法判断",
        "",
        str(payload.get("method") or "暂无。"),
        "",
        "### 实验判断",
        "",
        str(payload.get("experiment") or "暂无。"),
        "",
        "### 千问加分理由",
        "",
    ]
    lines.extend(f"- {item}" for item in strengths if str(item).strip())
    if not strengths:
        lines.append("- 暂无。")
    lines += ["", "### 千问主要顾虑", ""]
    lines.extend(f"- {item}" for item in weaknesses if str(item).strip())
    if not weaknesses:
        lines.append("- 暂无。")
    lines.append("")
    return lines


def _score_relevance(
    paper: Paper,
    classification: Classification,
    text: str,
    reasons: list[str],
    concerns: list[str],
) -> float:
    score = 0.0
    if classification.is_agent:
        score += 10.0
    if classification.primary_direction:
        score += 6.0
        reasons.append(f"已归入 {classification.primary_direction} 方向")
    if not classification.needs_review:
        score += 4.0
    else:
        concerns.append("分类置信度偏低，需要人工确认是否真正属于智能体论文")

    matched = [_normalize(keyword) for keyword in classification.matched_keywords]
    specific = [keyword for keyword in matched if keyword not in BROAD_MATCHES]
    score += min(8.0, len(specific) * 2.5 + max(0, len(matched) - len(specific)) * 0.8)
    if specific:
        reasons.append("命中较具体的智能体方向关键词")
    elif matched:
        concerns.append("主要命中泛化 agent 关键词，相关性需要复核")

    title_text = _normalize(paper.title)
    if any(marker in title_text for marker in AGENT_RELEVANCE_MARKERS):
        score += 4.0
    if sum(1 for marker in AGENT_RELEVANCE_MARKERS if marker in text) >= 3:
        score += 3.0
        reasons.append("标题/摘要中多处出现智能体任务或系统信号")
    return min(35.0, score)


def _score_marker_dimension(
    text: str,
    markers: list[str],
    maximum: float,
    reason: str,
    concern: str,
    reasons: list[str],
    concerns: list[str],
    add_concern: bool = True,
) -> float:
    hits = _count_marker_hits(text, markers)
    if hits:
        reasons.append(reason)
    elif add_concern:
        concerns.append(concern)
    if maximum <= 5.0:
        return min(maximum, hits * 1.5)
    return min(maximum, hits * (maximum / 5.0))


def _score_external_signal(paper: Paper, text: str, reasons: list[str]) -> float:
    if (paper.ccf_tier or "").upper() == "A":
        venue = paper.venue_name or paper.journal_ref or "CCF A 期刊"
        reasons.append(f"已发表于 CCF A 期刊：{venue}")
        return 10.0
    score = 0.0
    if paper.doi:
        score += 2.0
        reasons.append("包含 DOI 信号")
    if paper.journal_ref:
        score += 4.0
        reasons.append("包含期刊或会议引用信息")
    comment = _normalize(paper.comment or "")
    if comment and _count_marker_hits(comment, EXTERNAL_SIGNAL_MARKERS):
        score += 4.0
        reasons.append("comment 中包含接收、会议或 workshop 等外部信号")
    elif _count_marker_hits(text, EXTERNAL_SIGNAL_MARKERS):
        score += 2.0
        reasons.append("正文或摘要中出现会议/接收相关信号")
    return min(10.0, score)


def _score_penalty(
    paper: Paper,
    classification: Classification,
    text: str,
    concerns: list[str],
) -> float:
    penalty = 0.0
    if not classification.is_agent:
        penalty += 40.0
        concerns.append("分类结果不是智能体方向")
    if classification.needs_review:
        penalty += 8.0
    if len(_normalize(paper.abstract)) < 300:
        penalty += 5.0
        concerns.append("摘要过短，当前证据不足")
    unrelated = [marker for marker in UNRELATED_AGENT_MARKERS if marker in text]
    if unrelated:
        penalty += 30.0
        concerns.append(f"疑似非 AI 智能体语境：{', '.join(unrelated[:3])}")
    if "withdrawn" in text:
        penalty += 25.0
        concerns.append("论文可能已撤稿或撤回")
    return penalty


def _paper_metadata_text(paper: Paper) -> str:
    return _normalize(
        " ".join(
            [
                paper.title,
                paper.abstract,
                " ".join(paper.categories),
                paper.primary_category or "",
                paper.comment or "",
                paper.journal_ref or "",
                paper.doi or "",
            ]
        )
    )


def _count_marker_hits(text: str, markers: list[str]) -> int:
    return sum(1 for marker in markers if _normalize(marker) in text)


def _tier_for_score(score: float) -> str:
    if score >= 85.0:
        return "S"
    if score >= 70.0:
        return "A"
    if score >= 55.0:
        return "B"
    return "C"


def _recommendation_for_tier(tier: str) -> str:
    return {
        "S": "优先精读",
        "A": "推荐阅读",
        "B": "可以略读",
        "C": "仅归档，除非方向高度相关",
    }.get(tier, "待人工复核")


def _dedupe(values: list[str]) -> list[str]:
    seen: set[str] = set()
    deduped: list[str] = []
    for value in values:
        if value in seen:
            continue
        seen.add(value)
        deduped.append(value)
    return deduped


def _normalize(value: str) -> str:
    value = re.sub(r"[-_/]+", " ", value.lower())
    return re.sub(r"\s+", " ", value).strip()
