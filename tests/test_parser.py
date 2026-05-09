import unittest

from arxiv_agent.parser import parse_feed


SAMPLE_FEED = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom"
      xmlns:arxiv="http://arxiv.org/schemas/atom"
      xmlns:opensearch="http://a9.com/-/spec/opensearch/1.1/">
  <opensearch:totalResults>1</opensearch:totalResults>
  <entry>
    <id>http://arxiv.org/abs/2604.01234v2</id>
    <updated>2026-04-20T12:00:00Z</updated>
    <published>2026-04-18T12:00:00Z</published>
    <title>Tool-Using Agents for Scientific Workflows</title>
    <summary>We propose a tool-using agent that decomposes scientific tasks and calls external APIs. Experiments evaluate the method on benchmark workflows.</summary>
    <author><name>Alice Zhang</name></author>
    <author><name>Bob Li</name></author>
    <arxiv:primary_category term="cs.AI"/>
    <category term="cs.AI"/>
    <category term="cs.CL"/>
    <link href="http://arxiv.org/abs/2604.01234v2" rel="alternate" type="text/html"/>
    <link title="pdf" href="http://arxiv.org/pdf/2604.01234v2" rel="related" type="application/pdf"/>
    <arxiv:comment>12 pages</arxiv:comment>
  </entry>
</feed>
"""


class ParserTest(unittest.TestCase):
    def test_parse_feed(self):
        result = parse_feed(SAMPLE_FEED)

        self.assertEqual(result.total_results, 1)
        self.assertEqual(len(result.papers), 1)
        paper = result.papers[0]
        self.assertEqual(paper.arxiv_id, "2604.01234")
        self.assertEqual(paper.version, "2")
        self.assertEqual(paper.primary_category, "cs.AI")
        self.assertEqual(paper.authors, ["Alice Zhang", "Bob Li"])
        self.assertIn("2604.01234v2", paper.pdf_url)


if __name__ == "__main__":
    unittest.main()

