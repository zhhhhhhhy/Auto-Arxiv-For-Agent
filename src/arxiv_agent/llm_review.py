from __future__ import annotations

import json
import logging
import re
from dataclasses import replace
from datetime import UTC, datetime
from typing import Any

from .models import Classification, Paper, PaperSummary, QualityReview
from .qwen_client import QwenClient, QwenConfig

logger = logging.getLogger(__name__)


class QwenReviewEnhancer:
    """Use Qwen only for high-value paper review refinement."""

    def __init__(self, client: QwenClient, *, max_input_chars: int = 30_000) -> None:
        self.client = client
        self.max_input_chars = max_input_chars

    @classmethod
    def from_env(cls, *, max_input_chars: int = 30_000) -> "QwenReviewEnhancer | None":
        config = QwenConfig.from_env(require_api_key=False)
        if not config.api_key:
            logger.warning("Qwen review enabled but no Qwen/DashScope API key is configured.")
            return None
        return cls(QwenClient(config), max_input_chars=max_input_chars)

    def should_review(self, paper: Paper, rule_review: QualityReview) -> bool:
        return (paper.ccf_tier or "").upper() == "A" or rule_review.tier in {"S", "A"}

    def enhance(
        self,
        paper: Paper,
        classification: Classification,
        summary: PaperSummary,
        rule_review: QualityReview,
        *,
        full_text: str = "",
    ) -> QualityReview:
        if not self.should_review(paper, rule_review):
            return rule_review
        try:
            payload = self._call_qwen(paper, classification, summary, rule_review, full_text)
            return _merge_llm_review(rule_review, payload, self.client.config.model)
        except Exception as exc:
            logger.warning("Qwen review failed for %s: %s", paper.arxiv_id, exc)
            failed_payload = {
                "status": "failed",
                "provider": "qwen",
                "model": self.client.config.model,
                "error": str(exc),
                "reviewed_at": _now(),
            }
            return replace(
                rule_review,
                concerns=[*rule_review.concerns, "千问复评失败，当前保留规则评分"],
                llm_review=failed_payload,
            )

    def _call_qwen(
        self,
        paper: Paper,
        classification: Classification,
        summary: PaperSummary,
        rule_review: QualityReview,
        full_text: str,
    ) -> dict[str, Any]:
        text = _build_review_context(paper, classification, summary, rule_review, full_text, self.max_input_chars)
        response = self.client.chat(
            [
                {
                    "role": "system",
                    "content": (
                        "你是严格的计算机科学论文评审助手。请只基于用户提供的论文信息判断，"
                        "不要编造未提供的实验或结论。输出必须是合法 JSON。"
                    ),
                },
                {
                    "role": "user",
                    "content": text,
                },
            ],
            temperature=0.1,
            max_tokens=1600,
        )
        parsed = _parse_json_object(response)
        parsed["status"] = "ok"
        parsed["provider"] = "qwen"
        parsed["model"] = self.client.config.model
        parsed["reviewed_at"] = _now()
        return parsed


def _build_review_context(
    paper: Paper,
    classification: Classification,
    summary: PaperSummary,
    rule_review: QualityReview,
    full_text: str,
    max_input_chars: int,
) -> str:
    full_text = re.sub(r"\s+", " ", full_text or "").strip()[:max_input_chars]
    metadata = {
        "paper_id": paper.arxiv_id,
        "title": paper.title,
        "authors": paper.authors,
        "source": paper.source,
        "published": paper.published,
        "updated": paper.updated,
        "venue_name": paper.venue_name or paper.journal_ref,
        "ccf_tier": paper.ccf_tier,
        "ccf_area": paper.ccf_area,
        "doi": paper.doi,
        "categories": paper.categories,
        "abstract": paper.abstract,
        "primary_direction": classification.primary_direction,
        "matched_keywords": classification.matched_keywords,
        "summary": summary.as_dict(),
        "rule_review": rule_review.as_dict(),
        "pdf_text_excerpt": full_text,
    }
    return (
        "请对下面这篇 Agent 相关论文进行结构化复评。重点判断：贡献是否清楚、方法是否具体、"
        "实验是否充分、是否值得精读。请给出 0-100 分和 S/A/B/C 等级。"
        "\n\n输出 JSON schema：\n"
        "{\n"
        '  "score": 0-100,\n'
        '  "tier": "S|A|B|C",\n'
        '  "recommendation": "优先精读|推荐阅读|可以略读|仅归档",\n'
        '  "contribution": "一句话概括主要贡献",\n'
        '  "method": "具体方法思路",\n'
        '  "experiment": "实验/验证情况",\n'
        '  "strengths": ["优点1", "优点2"],\n'
        '  "weaknesses": ["不足1", "不足2"],\n'
        '  "decision_reason": "最终判断理由"\n'
        "}\n\n"
        "论文信息：\n"
        f"{json.dumps(metadata, ensure_ascii=False)}"
    )


def _parse_json_object(text: str) -> dict[str, Any]:
    stripped = text.strip()
    if stripped.startswith("```"):
        stripped = re.sub(r"^```(?:json)?\s*", "", stripped)
        stripped = re.sub(r"\s*```$", "", stripped)
    try:
        payload = json.loads(stripped)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", stripped, flags=re.DOTALL)
        if not match:
            raise
        payload = json.loads(match.group(0))
    if not isinstance(payload, dict):
        raise ValueError("Qwen review response must be a JSON object.")
    return payload


def _merge_llm_review(rule_review: QualityReview, payload: dict[str, Any], model: str) -> QualityReview:
    score = _valid_score(payload.get("score"), fallback=rule_review.score)
    tier = _valid_tier(payload.get("tier")) or _tier_for_score(score)
    recommendation = str(payload.get("recommendation") or _recommendation_for_tier(tier))
    strengths = _string_list(payload.get("strengths"))[:4]
    weaknesses = _string_list(payload.get("weaknesses"))[:4]
    decision_reason = str(payload.get("decision_reason") or "").strip()

    reasons = [*rule_review.reasons]
    if decision_reason:
        reasons.append(f"千问复评：{decision_reason}")
    reasons.extend(f"千问优点：{item}" for item in strengths)

    concerns = [*rule_review.concerns]
    concerns.extend(f"千问顾虑：{item}" for item in weaknesses)

    llm_review = {
        **payload,
        "score": score,
        "tier": tier,
        "recommendation": recommendation,
        "provider": payload.get("provider") or "qwen",
        "model": payload.get("model") or model,
        "reviewed_at": payload.get("reviewed_at") or _now(),
    }
    dimension_scores = {
        **rule_review.dimension_scores,
        "llm_score": score,
    }
    return QualityReview(
        score=score,
        tier=tier,
        recommendation=recommendation,
        reasons=_dedupe(reasons)[:10],
        concerns=_dedupe(concerns)[:8],
        evidence_source=f"{rule_review.evidence_source}+qwen",
        dimension_scores=dimension_scores,
        llm_review=llm_review,
    )


def _valid_score(value: Any, *, fallback: float) -> float:
    try:
        score = float(value)
    except (TypeError, ValueError):
        return fallback
    return round(max(0.0, min(100.0, score)), 1)


def _valid_tier(value: Any) -> str | None:
    tier = str(value or "").upper()
    return tier if tier in {"S", "A", "B", "C"} else None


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
        "C": "仅归档",
    }.get(tier, "待人工复核")


def _string_list(value: Any) -> list[str]:
    if not isinstance(value, list):
        return []
    return [str(item).strip() for item in value if str(item).strip()]


def _dedupe(values: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for value in values:
        if value in seen:
            continue
        seen.add(value)
        result.append(value)
    return result


def _now() -> str:
    return datetime.now(UTC).isoformat()
