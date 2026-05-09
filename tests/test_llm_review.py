import unittest

from arxiv_agent.classifier import classify_paper
from arxiv_agent.llm_review import QwenReviewEnhancer
from arxiv_agent.models import Paper, PaperSummary, QualityReview, TopicConfig
from arxiv_agent.qwen_client import QwenConfig


def make_paper(ccf_tier=None) -> Paper:
    return Paper(
        arxiv_id="2605.00001",
        raw_id="2605.00001v1",
        version="1",
        title="Tool-Using Agents with Strong Benchmarks",
        abstract="We propose a tool-using agent framework with benchmark experiments and baselines.",
        authors=["Alice"],
        categories=["cs.AI"],
        primary_category="cs.AI",
        published="2026-05-01T00:00:00Z",
        updated="2026-05-02T00:00:00Z",
        abstract_url="http://arxiv.org/abs/2605.00001v1",
        pdf_url=None,
        ccf_tier=ccf_tier,
        venue_name="ACM Transactions on Computer Systems" if ccf_tier else None,
    )


def make_summary() -> PaperSummary:
    return PaperSummary(
        problem="problem",
        difficulty="difficulty",
        approach="approach",
        method="method",
        short_review="review",
    )


class FakeQwenClient:
    def __init__(self, content: str) -> None:
        self.content = content
        self.config = QwenConfig(api_key="fake", model="qwen-test")
        self.calls = 0

    def chat(self, messages, *, temperature=0.2, max_tokens=1200):
        self.calls += 1
        self.messages = messages
        return self.content


class LlmReviewTest(unittest.TestCase):
    def test_enhances_top_tier_review_with_qwen_json(self):
        client = FakeQwenClient(
            """
            {
              "score": 82,
              "tier": "A",
              "recommendation": "推荐阅读",
              "contribution": "提出工具智能体框架",
              "method": "结合规划和工具调用",
              "experiment": "有 benchmark 和 baseline",
              "strengths": ["问题清楚", "实验信号明确"],
              "weaknesses": ["需要检查代码"],
              "decision_reason": "贡献和实验较完整"
            }
            """
        )
        paper = make_paper()
        topic = TopicConfig(
            name="tool_use_agents",
            storage_dir="tool_use_agents",
            categories=["cs.AI"],
            keywords=["tool-using agent", "agent"],
        )
        classification = classify_paper(paper, [topic])
        rule_review = QualityReview(score=78, tier="A", recommendation="推荐阅读")

        enhanced = QwenReviewEnhancer(client).enhance(
            paper,
            classification,
            make_summary(),
            rule_review,
            full_text="method experiment benchmark baseline",
        )

        self.assertEqual(client.calls, 1)
        self.assertEqual(enhanced.score, 82.0)
        self.assertEqual(enhanced.tier, "A")
        self.assertEqual(enhanced.llm_review["model"], "qwen-test")
        self.assertIn("qwen", enhanced.evidence_source)
        self.assertTrue(any("千问优点" in reason for reason in enhanced.reasons))

    def test_reviews_ccf_a_even_when_rule_tier_is_b(self):
        client = FakeQwenClient('{"score": 71, "tier": "A", "recommendation": "推荐阅读"}')
        paper = make_paper(ccf_tier="A")
        topic = TopicConfig(
            name="tool_use_agents",
            storage_dir="tool_use_agents",
            categories=["cs.AI"],
            keywords=["tool-using agent", "agent"],
        )
        classification = classify_paper(paper, [topic])
        rule_review = QualityReview(score=58, tier="B", recommendation="可以略读")

        enhanced = QwenReviewEnhancer(client).enhance(
            paper,
            classification,
            make_summary(),
            rule_review,
        )

        self.assertEqual(client.calls, 1)
        self.assertEqual(enhanced.tier, "A")


if __name__ == "__main__":
    unittest.main()
