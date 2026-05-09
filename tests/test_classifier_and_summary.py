import unittest

from arxiv_agent.classifier import classify_paper
from arxiv_agent.models import Paper, TopicConfig
from arxiv_agent.quality import QualityReviewer, render_quality_review_markdown
from arxiv_agent.summarizer import MetadataSummarizer, render_summary_markdown


def make_paper(title: str, abstract: str) -> Paper:
    return Paper(
        arxiv_id="2604.01234",
        raw_id="2604.01234v1",
        version="1",
        title=title,
        abstract=abstract,
        authors=["Alice"],
        categories=["cs.AI"],
        primary_category="cs.AI",
        published="2026-04-01T00:00:00Z",
        updated="2026-04-01T00:00:00Z",
        abstract_url="http://arxiv.org/abs/2604.01234v1",
        pdf_url="http://arxiv.org/pdf/2604.01234v1",
    )


class ClassifierSummaryTest(unittest.TestCase):
    def test_classifies_tool_agent_and_renders_required_sections(self):
        topics = [
            TopicConfig(
                name="tool_use_agents",
                storage_dir="tool_use_agents",
                categories=["cs.AI"],
                keywords=["tool use", "tool-using agent", "agent"],
                priority=10,
            )
        ]
        paper = make_paper(
            "Tool-Using Agents for Scientific Workflows",
            "We propose a tool-using agent that calls external APIs. Experiments evaluate the method.",
        )

        classification = classify_paper(paper, topics)
        summary = MetadataSummarizer().summarize(paper, classification)
        markdown = render_summary_markdown(paper, classification, summary)

        self.assertTrue(classification.is_agent)
        self.assertEqual(classification.primary_direction, "tool_use_agents")
        self.assertIn("## 论文想解决的问题", markdown)
        self.assertIn("## 论文的难点", markdown)
        self.assertIn("## 论文解决思路", markdown)
        self.assertIn("## 论文的解决方式", markdown)
        self.assertIn("工具调用智能体", summary.problem)
        self.assertNotIn("We propose", summary.problem)
        self.assertNotIn("We propose", summary.approach)
        self.assertNotIn("Experiments evaluate", summary.method)

    def test_filters_non_agent_excluded_usage(self):
        topics = [
            TopicConfig(
                name="llm_agents",
                storage_dir="llm_agents",
                categories=["cs.AI"],
                keywords=["agent"],
                exclude_keywords=["chemical agent"],
            )
        ]
        paper = make_paper(
            "A Study of Chemical Agent Detection",
            "This paper studies chemical agent detection in sensor streams.",
        )

        classification = classify_paper(paper, topics)

        self.assertFalse(classification.is_agent)
        self.assertIn("chemical agent", classification.excluded_keywords)

    def test_category_only_does_not_match_every_direction(self):
        topics = [
            TopicConfig(
                name="llm_agents",
                storage_dir="llm_agents",
                categories=["cs.AI"],
                keywords=["LLM agent", "agentic"],
                priority=100,
            ),
            TopicConfig(
                name="software_engineering_agents",
                storage_dir="software_engineering_agents",
                categories=["cs.SE", "cs.AI"],
                keywords=["software engineering agent"],
                priority=10,
            ),
        ]
        paper = make_paper(
            "Reliable Coding Environments for Software Engineering Agents",
            "This paper studies software engineering agents for repository workflows.",
        )

        classification = classify_paper(paper, topics)

        self.assertTrue(classification.is_agent)
        self.assertEqual(classification.primary_direction, "software_engineering_agents")
        self.assertEqual(classification.matched_directions, ["software_engineering_agents"])

    def test_specific_new_direction_beats_generic_llm_agent_match(self):
        topics = [
            TopicConfig(
                name="llm_agents",
                storage_dir="llm_agents",
                categories=["cs.AI"],
                keywords=["LLM agent", "language agent"],
                priority=100,
            ),
            TopicConfig(
                name="scientific_discovery_agents",
                storage_dir="scientific_discovery_agents",
                categories=["cs.AI"],
                keywords=["scientific discovery agent", "research agent"],
                priority=64,
            ),
        ]
        paper = make_paper(
            "LLM Agents for Scientific Discovery",
            "We build a scientific discovery agent that acts as a research agent for experiment planning.",
        )

        classification = classify_paper(paper, topics)
        summary = MetadataSummarizer().summarize(paper, classification)

        self.assertTrue(classification.is_agent)
        self.assertEqual(classification.primary_direction, "scientific_discovery_agents")
        self.assertIn("科研发现智能体", summary.problem)

    def test_quality_review_scores_strong_agent_paper_highly(self):
        topics = [
            TopicConfig(
                name="tool_use_agents",
                storage_dir="tool_use_agents",
                categories=["cs.AI"],
                keywords=["tool use", "tool-using agent", "agent"],
                priority=10,
            )
        ]
        paper = make_paper(
            "Tool-Using Agents with Reproducible Benchmarks",
            (
                "We propose a tool-using agent framework with a new benchmark, "
                "strong baselines, ablation experiments, and a released dataset. "
                "Code is available on GitHub, and experiments evaluate the method "
                "against prior agent systems."
            ),
        )
        classification = classify_paper(paper, topics)
        summary = MetadataSummarizer().summarize(paper, classification)

        review = QualityReviewer().review(
            paper,
            classification,
            summary,
            full_text=(
                "Method Architecture Implementation. Experiments compare baselines. "
                "Ablation and benchmark results are reported. GitHub code and datasets "
                "are released in the appendix."
            )
            * 80,
        )
        markdown = render_quality_review_markdown(paper, classification, review)

        self.assertGreaterEqual(review.score, 70.0)
        self.assertIn(review.tier, {"S", "A"})
        self.assertIn("质量评审", markdown)
        self.assertIn("推荐动作", markdown)

    def test_quality_review_penalizes_weak_or_ambiguous_agent_usage(self):
        topics = [
            TopicConfig(
                name="llm_agents",
                storage_dir="llm_agents",
                categories=["cs.AI"],
                keywords=["agent"],
                priority=1,
            )
        ]
        paper = make_paper(
            "Agent Study",
            "This short abstract mentions an agent but gives no experiment.",
        )
        classification = classify_paper(paper, topics)
        summary = MetadataSummarizer().summarize(paper, classification)

        review = QualityReviewer().review(paper, classification, summary)

        self.assertEqual(review.tier, "C")
        self.assertTrue(review.concerns)


if __name__ == "__main__":
    unittest.main()
