import tempfile
import unittest
from pathlib import Path

import daily_collect


class DailyCollectSummaryTest(unittest.TestCase):
    def test_generate_summary_expands_only_top_tier_quality_review(self):
        top_paper = {
            "arxiv_id": "2605.00001",
            "title": "A Strong Agent Paper",
            "authors": ["Alice", "Bob"],
            "categories": ["cs.AI"],
            "updated": "2026-05-08T01:00:00Z",
            "published": "2026-05-08T01:00:00Z",
            "pdf_url": "https://arxiv.org/pdf/2605.00001",
            "abstract_url": "https://arxiv.org/abs/2605.00001",
            "abstract": (
                "We propose a tool-using agent framework for long-horizon tasks. "
                "The agent plans with external tools in a dynamic environment. "
                "Experiments on a benchmark show improvements over strong baselines."
            ),
            "direction": "tool_use_agents",
            "matched_keywords": ["tool", "agent"],
            "problem": "研究问题内容",
            "difficulty": "关键难点内容",
            "approach": "核心思路内容",
            "method": "方法路径内容",
            "short_review": "短评内容",
            "quality_score": 86.0,
            "quality_tier": "S",
            "quality_recommendation": "精读",
            "quality_reasons": ["强理由"],
            "quality_concerns": ["轻微顾虑"],
            "summary_path": "data/tool/summary.md",
            "review_path": "data/tool/review.md",
            "publication": {
                "ccf_tier": "A",
                "journal_name": "ACM Transactions on Computer Systems",
                "journal_abbr": "TOCS",
                "publication_date": "2026-05-01",
                "published_version_url": "https://doi.org/10.1145/123",
                "match_type": "direct_ccf_source",
            },
        }
        skim_paper = {
            **top_paper,
            "arxiv_id": "2605.00002",
            "title": "A Weaker Agent Paper",
            "quality_score": 60.0,
            "quality_tier": "B",
            "quality_recommendation": "略读",
            "quality_reasons": ["弱理由不应出现在日报"],
            "quality_concerns": ["弱顾虑不应出现在日报"],
            "review_path": "data/tool/review-b.md",
        }
        with tempfile.TemporaryDirectory() as tmpdir:
            output = Path(tmpdir) / "summary.md"

            daily_collect._generate_summary([top_paper, skim_paper], "2026-05-08", output)
            text = output.read_text(encoding="utf-8")

        self.assertIn("核心思路内容", text)
        self.assertIn("方法路径内容", text)
        self.assertIn("正式发表时间", text)
        self.assertIn("2026-05-01", text)
        self.assertIn("摘要线索", text)
        self.assertIn("评估意见（仅 S/A）", text)
        self.assertIn("推荐理由：强理由", text)
        self.assertIn("简要概览", text)
        self.assertNotIn("弱理由不应出现在日报", text)
        self.assertNotIn("弱顾虑不应出现在日报", text)


if __name__ == "__main__":
    unittest.main()
