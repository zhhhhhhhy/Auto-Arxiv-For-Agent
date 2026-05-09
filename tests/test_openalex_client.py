import unittest

from arxiv_agent.ccf_config import CcfJournal
from arxiv_agent.openalex_client import normalize_doi, parse_work


class OpenAlexClientTest(unittest.TestCase):
    def test_parse_work_reconstructs_abstract_and_source_fields(self):
        payload = {
            "id": "https://openalex.org/W123",
            "doi": "https://doi.org/10.1145/123",
            "display_name": "Agent Systems in CCF Journals",
            "abstract_inverted_index": {"Agent": [0], "systems": [1], "work": [2]},
            "publication_date": "2026-05-01",
            "updated_date": "2026-05-02T00:00:00",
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

        work = parse_work(payload)

        self.assertEqual(work.abstract, "Agent systems work")
        self.assertEqual(work.doi, "10.1145/123")
        self.assertEqual(work.source_id, "https://openalex.org/S193109227")
        self.assertEqual(work.pdf_url, "https://example.org/paper.pdf")
        self.assertEqual(work.authors, ["Alice Smith"])

    def test_openalex_work_to_paper_uses_doi_internal_id(self):
        journal = CcfJournal(
            abbr="TOCS",
            full_name="ACM Transactions on Computer Systems",
            area="systems",
            tier="A",
            dblp_url="https://dblp.org/db/journals/tocs/",
            openalex_source_id="https://openalex.org/S193109227",
            issn_l="0734-2071",
        )
        work = parse_work(
            {
                "id": "https://openalex.org/W123",
                "doi": "https://doi.org/10.1145/123",
                "display_name": "Tool Agent Paper",
                "publication_date": "2026-05-01",
                "authorships": [],
                "primary_location": {"source": {"id": journal.openalex_source_id}},
            }
        )

        paper = work.to_paper(journal)

        self.assertEqual(paper.arxiv_id, "doi:10.1145/123")
        self.assertEqual(paper.source, "openalex")
        self.assertEqual(paper.ccf_tier, "A")
        self.assertEqual(paper.venue_name, journal.full_name)

    def test_normalize_doi(self):
        self.assertEqual(normalize_doi("https://doi.org/10.1145/ABC"), "10.1145/abc")
        self.assertEqual(normalize_doi("doi:10.1109/XYZ"), "10.1109/xyz")


if __name__ == "__main__":
    unittest.main()
