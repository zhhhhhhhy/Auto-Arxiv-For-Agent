from datetime import UTC, datetime
import tempfile
from pathlib import Path
import unittest

from arxiv_agent.models import AppConfig, Paper, RunStats
from arxiv_agent.models import TopicConfig
from arxiv_agent.runner import AgentRunner, _is_recent, _topic_sorted_newest_first
from arxiv_agent.storage import Storage


def make_paper(updated: str, published: str) -> Paper:
    return Paper(
        arxiv_id="2604.00001",
        raw_id="2604.00001v1",
        version="1",
        title="Recent Agent Paper",
        abstract="We propose an agent.",
        authors=["Alice"],
        categories=["cs.AI"],
        primary_category="cs.AI",
        published=published,
        updated=updated,
        abstract_url="http://arxiv.org/abs/2604.00001v1",
        pdf_url="http://arxiv.org/pdf/2604.00001v1",
    )


class RunnerDateFilterTest(unittest.TestCase):
    def test_recent_if_updated_after_cutoff(self):
        paper = make_paper("2026-04-28T12:00:00Z", "2026-04-01T12:00:00Z")
        cutoff = datetime(2026, 4, 26, tzinfo=UTC)

        self.assertTrue(_is_recent(paper, cutoff))

    def test_old_if_both_dates_before_cutoff(self):
        paper = make_paper("2026-04-20T12:00:00Z", "2026-04-01T12:00:00Z")
        cutoff = datetime(2026, 4, 26, tzinfo=UTC)

        self.assertFalse(_is_recent(paper, cutoff))

    def test_topic_sorted_newest_first(self):
        topic = TopicConfig(
            name="llm_agents",
            storage_dir="llm_agents",
            sort_by="lastUpdatedDate",
            sort_order="descending",
        )

        self.assertTrue(_topic_sorted_newest_first(topic))

    def test_existing_local_file_record_skips_duplicate_file_write(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            base = Path(tmpdir)
            topic = TopicConfig(
                name="tool_use_agents",
                storage_dir="tool_use_agents",
                categories=["cs.AI"],
                keywords=["tool use", "agent"],
            )
            config = AppConfig(
                topics=[topic],
                index_path=str(base / "index"),
                paper_store_path=str(base / "data"),
                export_path=str(base / "exports"),
                rate_limit_seconds=3.0,
            )
            storage = Storage(config.index_path)
            storage.init_schema()
            runner = AgentRunner(config)
            fake_client = FakeClient()
            runner.client = fake_client
            stats = RunStats()
            paper = make_paper("2026-04-28T12:00:00Z", "2026-04-01T12:00:00Z")

            runner._process_paper(paper, storage, stats)
            runner._process_paper(paper, storage, stats)

            paper_dirs = [
                path
                for path in (base / "data" / "tool_use_agents").iterdir()
                if path.is_dir()
            ]
            self.assertEqual(stats.inserted, 1)
            self.assertEqual(stats.skipped, 1)
            self.assertEqual(stats.stored_files, 1)
            self.assertEqual(fake_client.download_count, 1)
            self.assertEqual(len(paper_dirs), 1)


class FakeClient:
    def __init__(self) -> None:
        self.download_count = 0

    def download_pdf(self, _pdf_url: str) -> bytes:
        self.download_count += 1
        return b"%PDF-1.4\nfake pdf\n"


if __name__ == "__main__":
    unittest.main()
