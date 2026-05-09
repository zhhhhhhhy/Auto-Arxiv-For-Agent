import tempfile
import unittest
from pathlib import Path

import daily_ccf_collect


class DailyCcfCollectTest(unittest.TestCase):
    def test_generate_summary_has_ccf_section_and_quality_tiers(self):
        paper = {
            "paper_id": "doi:10.1145/123",
            "title": "A Tool Agent for Systems",
            "authors": ["Alice"],
            "direction": "tool_use_agents",
            "quality_tier": "A",
            "quality_score": 78.0,
            "quality_recommendation": "推荐阅读",
            "quality_reasons": ["已发表于 CCF A 期刊"],
            "quality_concerns": [],
            "summary_path": "data/tool/summary.md",
            "review_path": "data/tool/review.md",
            "publication": {
                "journal_name": "ACM Transactions on Computer Systems",
                "journal_abbr": "TOCS",
                "ccf_tier": "A",
                "publication_date": "2026-05-01",
                "doi": "10.1145/123",
                "match_type": "direct_ccf_source",
                "matched_at": "2026-05-09T03:00:00+00:00",
                "published_version_url": "https://doi.org/10.1145/123",
            },
            "problem": "problem",
            "difficulty": "difficulty",
            "approach": "approach",
            "method": "method",
            "short_review": "review",
            "abstract": (
                "We introduce an agent system for tool execution. "
                "Experiments on a benchmark evaluate the method against baselines."
            ),
            "pdf_url": "https://example.org/paper.pdf",
            "paper_url": "https://doi.org/10.1145/123",
        }
        with tempfile.TemporaryDirectory() as tmpdir:
            output = Path(tmpdir) / "summary.md"

            daily_ccf_collect._generate_summary([paper], "2026-05-09", output)
            text = output.read_text(encoding="utf-8")

        self.assertIn("CCF A 已发表/新匹配", text)
        self.assertIn("推荐精读", text)
        self.assertIn("A（78.0/100）", text)
        self.assertIn("direct_ccf_source", text)
        self.assertIn("正式发表时间", text)
        self.assertIn("核心思路", text)
        self.assertIn("方法路径", text)
        self.assertIn("摘要线索", text)
        self.assertIn("评估意见（仅 S/A）", text)

    def test_merge_ccf_papers_into_main_daily_summary_with_publication_date(self):
        paper = {
            "paper_id": "doi:10.1145/123",
            "title": "A Tool Agent for Systems",
            "authors": ["Alice"],
            "direction": "tool_use_agents",
            "quality_tier": "A",
            "quality_score": 78.0,
            "quality_recommendation": "推荐阅读",
            "quality_reasons": ["已发表于 CCF A 期刊"],
            "quality_concerns": [],
            "summary_path": "data/tool/summary.md",
            "review_path": "data/tool/review.md",
            "publication": {
                "journal_name": "ACM Transactions on Computer Systems",
                "journal_abbr": "TOCS",
                "ccf_tier": "A",
                "publication_date": "2026-05-01",
                "doi": "10.1145/123",
                "match_type": "direct_ccf_source",
                "matched_at": "2026-05-09T03:00:00+00:00",
                "published_version_url": "https://doi.org/10.1145/123",
            },
            "problem": "problem",
            "difficulty": "difficulty",
            "approach": "approach",
            "method": "method",
            "short_review": "review",
            "abstract": "We introduce an agent system.",
            "pdf_url": "https://example.org/paper.pdf",
            "paper_url": "https://doi.org/10.1145/123",
        }
        with tempfile.TemporaryDirectory() as tmpdir:
            output = Path(tmpdir) / "20260509_summary.md"
            output.write_text("# 智能体论文日报 · 2026-05-08\n\n旧内容\n", encoding="utf-8")

            daily_ccf_collect._merge_into_main_daily_summary([paper], "2026-05-09", output)
            daily_ccf_collect._merge_into_main_daily_summary([paper], "2026-05-09", output)
            text = output.read_text(encoding="utf-8")

        self.assertEqual(text.count("当日新发现 CCF A 已发表论文"), 1)
        self.assertIn("A Tool Agent for Systems", text)
        self.assertIn("正式发表时间", text)
        self.assertIn("2026-05-01", text)


if __name__ == "__main__":
    unittest.main()
