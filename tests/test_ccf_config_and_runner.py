import json
import tempfile
import unittest
from pathlib import Path

from arxiv_agent.ccf_config import CcfConfigError, CcfJournal, load_ccf_journals
from arxiv_agent.ccf_runner import CcfJournalRunner, find_matching_record
from arxiv_agent.models import AppConfig, Paper, TopicConfig
from arxiv_agent.openalex_client import parse_work
from arxiv_agent.storage import Storage


def make_topic() -> TopicConfig:
    return TopicConfig(
        name="tool_use_agents",
        storage_dir="tool_use_agents",
        categories=["cs.AI"],
        keywords=["tool agent", "tool-using agent", "agent"],
        priority=10,
    )


def make_config(base: Path) -> AppConfig:
    return AppConfig(
        topics=[make_topic()],
        index_path=str(base / "index"),
        paper_store_path=str(base / "data"),
        export_path=str(base / "exports"),
        download_pdfs=True,
    )


def make_journal() -> CcfJournal:
    return CcfJournal(
        abbr="TOCS",
        full_name="ACM Transactions on Computer Systems",
        area="systems",
        tier="A",
        dblp_url="https://dblp.org/db/journals/tocs/",
        openalex_source_id="https://openalex.org/S193109227",
        issn_l="0734-2071",
    )


def make_work(title: str = "A Tool Agent for Systems") -> object:
    return parse_work(
        {
            "id": "https://openalex.org/W123",
            "doi": "https://doi.org/10.1145/123",
            "display_name": title,
            "abstract_inverted_index": {
                "We": [0],
                "propose": [1],
                "a": [2],
                "tool": [3],
                "agent": [4],
                "benchmark": [5],
                "with": [6],
                "baseline": [7],
                "experiments": [8],
                "and": [9],
                "code": [10],
            },
            "publication_date": "2026-05-01",
            "updated_date": "2026-05-02",
            "authorships": [{"author": {"display_name": "Alice Smith"}}],
            "primary_location": {
                "landing_page_url": "https://doi.org/10.1145/123",
                "source": {
                    "id": "https://openalex.org/S193109227",
                    "display_name": "ACM Transactions on Computer Systems",
                },
            },
            "best_oa_location": {"pdf_url": "https://example.org/paper.pdf"},
        }
    )


class FakeOpenAlexClient:
    def __init__(self, works=None) -> None:
        self.works = works or []
        self.download_count = 0
        self.doi_work = None
        self.search_results = []

    def list_works_for_source(self, *_args, **_kwargs):
        return list(self.works)

    def get_work_by_doi(self, _doi):
        return self.doi_work

    def search_works_by_title(self, _title, max_results=10):
        return self.search_results[:max_results]

    def download_pdf(self, _pdf_url):
        self.download_count += 1
        return b"%PDF-1.4\nfake\n"


class CcfConfigRunnerTest(unittest.TestCase):
    def test_load_ccf_config_validates_required_fields(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "ccf.toml"
            path.write_text(
                """
[[journals]]
abbr = "TOCS"
full_name = "ACM Transactions on Computer Systems"
area = "systems"
tier = "A"
dblp_url = "https://dblp.org/db/journals/tocs/"
openalex_source_id = "https://openalex.org/S193109227"
issn_l = "0734-2071"
aliases = ["TOCS"]
""".strip(),
                encoding="utf-8",
            )

            journals = load_ccf_journals(path)

            self.assertEqual(len(journals), 1)
            self.assertEqual(journals[0].abbr, "TOCS")

    def test_load_ccf_config_rejects_missing_source_or_non_a(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "bad.toml"
            path.write_text(
                """
[[journals]]
abbr = "X"
full_name = "Bad Journal"
area = "systems"
tier = "B"
dblp_url = "https://example.org"
openalex_source_id = "https://openalex.org/S1"
issn_l = "0000-0000"
""".strip(),
                encoding="utf-8",
            )

            with self.assertRaises(CcfConfigError):
                load_ccf_journals(path)

    def test_ccf_runner_archives_agent_work_and_downloads_only_oa_pdf(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            base = Path(tmpdir)
            journal = make_journal()
            fake_client = FakeOpenAlexClient([make_work()])
            runner = CcfJournalRunner(make_config(base), [journal], client=fake_client)

            stats = runner.run_journal_collection(days=90, max_results_per_journal=10)

            self.assertEqual(stats.fetched, 1)
            self.assertEqual(stats.inserted, 1)
            self.assertEqual(stats.filtered, 0)
            self.assertEqual(fake_client.download_count, 1)
            index = json.loads((base / "index" / "papers_index.json").read_text(encoding="utf-8"))
            record = index["papers"]["doi:10.1145/123"]
            self.assertEqual(record["publication"]["ccf_tier"], "A")
            self.assertTrue(Path(record["files"]["review_path"]).exists())
            self.assertIn("已发表于 CCF A 期刊", Path(record["files"]["review_path"]).read_text(encoding="utf-8"))

    def test_ccf_runner_filters_non_agent_work(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            base = Path(tmpdir)
            work = parse_work(
                {
                    "id": "https://openalex.org/W999",
                    "doi": "https://doi.org/10.1145/999",
                    "display_name": "Cryptographic Hash Functions",
                    "abstract_inverted_index": {"Cryptographic": [0], "hash": [1], "functions": [2]},
                    "publication_date": "2026-05-01",
                    "authorships": [{"author": {"display_name": "Alice Smith"}}],
                    "primary_location": {
                        "source": {
                            "id": "https://openalex.org/S193109227",
                            "display_name": "ACM Transactions on Computer Systems",
                        },
                    },
                }
            )
            fake_client = FakeOpenAlexClient([work])
            runner = CcfJournalRunner(make_config(base), [make_journal()], client=fake_client)

            stats = runner.run_journal_collection()

            self.assertEqual(stats.filtered, 1)
            index = json.loads((base / "index" / "papers_index.json").read_text(encoding="utf-8"))
            self.assertEqual(index["papers"], {})

    def test_match_existing_by_doi_updates_original_record(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            base = Path(tmpdir)
            config = make_config(base)
            storage = Storage(config.index_path)
            storage.init_schema()
            paper = Paper(
                arxiv_id="2605.00001",
                raw_id="2605.00001v1",
                version="1",
                title="A Tool Agent for Systems",
                abstract="We propose a tool agent benchmark.",
                authors=["Alice Smith"],
                categories=["cs.AI"],
                primary_category="cs.AI",
                published="2026-05-01T00:00:00Z",
                updated="2026-05-02T00:00:00Z",
                abstract_url="http://arxiv.org/abs/2605.00001v1",
                pdf_url=None,
                doi="10.1145/123",
            )
            storage.upsert_paper(paper)
            storage.save_classification(
                paper.arxiv_id,
                __import__("arxiv_agent.classifier", fromlist=["classify_paper"]).classify_paper(paper, [make_topic()]),
            )
            storage.close()
            fake_client = FakeOpenAlexClient()
            fake_client.doi_work = make_work()
            runner = CcfJournalRunner(config, [make_journal()], client=fake_client)

            stats = runner.run_match_existing(lookback_years=2, batch_size=10)

            self.assertEqual(stats.matched_existing, 1)
            index = json.loads((base / "index" / "papers_index.json").read_text(encoding="utf-8"))
            self.assertIn("2605.00001", index["papers"])
            self.assertNotIn("doi:10.1145/123", index["papers"])
            self.assertEqual(index["papers"]["2605.00001"]["publication"]["match_type"], "doi")

    def test_title_author_year_match_threshold(self):
        work = make_work("A Tool Agent for Systems")
        index = {
            "papers": {
                "2605.00001": {
                    "paper": {
                        "title": "A Tool Agent for Systems",
                        "authors": ["Alice Smith"],
                        "published": "2026-01-01T00:00:00Z",
                    }
                },
                "2605.00002": {
                    "paper": {
                        "title": "Unrelated Cryptography",
                        "authors": ["Alice Smith"],
                        "published": "2026-01-01T00:00:00Z",
                    }
                },
            }
        }

        self.assertEqual(find_matching_record(index, work), "2605.00001")


if __name__ == "__main__":
    unittest.main()
