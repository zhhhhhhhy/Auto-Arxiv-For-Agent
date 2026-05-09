import tempfile
import unittest
from pathlib import Path

from arxiv_agent.file_store import FileStore
from arxiv_agent.exporter import export_rows_to_markdown
from arxiv_agent.models import Classification, Paper, PaperSummary, QualityReview
from arxiv_agent.storage import Storage


class StorageFileStoreTest(unittest.TestCase):
    def test_upsert_and_write_files(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            base = Path(tmpdir)
            index_path = base / "index"
            paper_store = base / "data"
            storage = Storage(index_path)
            storage.init_schema()

            paper = Paper(
                arxiv_id="2604.01234",
                raw_id="2604.01234v1",
                version="1",
                title="Tool-Using Agents for Scientific Workflows",
                abstract="We propose a tool-using agent.",
                authors=["Alice"],
                categories=["cs.AI"],
                primary_category="cs.AI",
                published="2026-04-01T00:00:00Z",
                updated="2026-04-01T00:00:00Z",
                abstract_url="http://arxiv.org/abs/2604.01234v1",
                pdf_url="http://arxiv.org/pdf/2604.01234v1",
            )
            classification = Classification(
                is_agent=True,
                primary_direction="tool_use_agents",
                storage_dir="tool_use_agents",
                matched_directions=["tool_use_agents"],
                matched_keywords=["tool use", "agent"],
                score=4.0,
            )
            summary = PaperSummary(
                problem="problem",
                difficulty="difficulty",
                approach="approach",
                method="method",
                short_review="review",
            )
            quality = QualityReview(
                score=78.0,
                tier="A",
                recommendation="推荐阅读",
                reasons=["实验信号明确"],
                concerns=["需要复核代码可用性"],
                dimension_scores={
                    "relevance": 30.0,
                    "method": 20.0,
                    "evaluation": 12.0,
                    "reproducibility": 6.0,
                    "external_signal": 5.0,
                    "novelty": 5.0,
                    "penalty": 0.0,
                },
            )

            self.assertEqual(storage.upsert_paper(paper), "inserted")
            self.assertEqual(storage.upsert_paper(paper), "skipped")
            storage.save_relations(paper)
            storage.save_classification(paper.arxiv_id, classification)
            storage.save_summary(paper.arxiv_id, summary)
            self.assertFalse(storage.has_file_record(paper.arxiv_id))

            file_store = FileStore(paper_store)
            record = file_store.write_paper(
                paper,
                classification,
                summary,
                pdf_bytes=b"%PDF-1.4\nfake pdf\n",
            )
            record = file_store.write_quality_review(
                record,
                paper,
                classification,
                quality,
            )
            review_path = Path(record.review_path)
            existing_pdf = file_store.find_existing_pdf(paper, classification)
            reused_record = file_store.write_paper(paper, classification, summary)
            direction_summaries = file_store.write_direction_summaries(
                ["tool_use_agents"]
            )
            storage.save_quality_review(paper.arxiv_id, quality)
            storage.save_file_record(record)
            self.assertTrue(storage.has_file_record(paper.arxiv_id))
            self.assertTrue(storage.has_quality_review(paper.arxiv_id))
            rows = storage.recent_papers(limit=10)
            export_path = export_rows_to_markdown(rows, base / "exports" / "recent.md")
            storage.close()

            self.assertTrue(Path(record.metadata_path).exists())
            self.assertTrue(Path(record.summary_path).exists())
            self.assertTrue(review_path.exists())
            self.assertEqual(Path(record.review_path), review_path)
            self.assertTrue(Path(record.pdf_path).exists())
            self.assertEqual(Path(existing_pdf), Path(record.pdf_path))
            self.assertEqual(Path(reused_record.pdf_path), Path(record.pdf_path))
            self.assertIn("pdf_exists", reused_record.status)
            self.assertEqual(rows[0]["quality_tier"], "A")
            self.assertEqual(rows[0]["review_path"], str(review_path))
            self.assertIn("tool_use_agents", record.paper_dir)
            self.assertNotIn("2026", Path(record.paper_dir).parts)
            self.assertEqual(len(direction_summaries), 1)
            self.assertTrue((paper_store / "tool_use_agents" / "summary.md").exists())
            direction_summary = (paper_store / "tool_use_agents" / "summary.md").read_text(
                encoding="utf-8"
            )
            self.assertIn("工具调用智能体论文汇总", direction_summary)
            self.assertIn("质量评级: A", direction_summary)
            self.assertIn("论文想解决的问题", direction_summary)
            self.assertIn("Tool-Using Agents for Scientific Workflows", direction_summary)
            self.assertTrue(export_path.exists())
            exported = export_path.read_text(encoding="utf-8")
            self.assertIn("质量评级: A（78.0/100）", exported)
            self.assertIn(str(review_path), exported)
            self.assertTrue((index_path / "papers_index.json").exists())
            self.assertTrue((index_path / "runs_index.json").exists())
            self.assertFalse((base / "papers.sqlite3").exists())


if __name__ == "__main__":
    unittest.main()
