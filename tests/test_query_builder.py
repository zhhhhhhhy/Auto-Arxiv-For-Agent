import unittest

from arxiv_agent.models import TopicConfig
from arxiv_agent.query import build_search_query


class QueryBuilderTest(unittest.TestCase):
    def test_builds_agent_topic_query(self):
        topic = TopicConfig(
            name="tool_use_agents",
            storage_dir="tool_use_agents",
            categories=["cs.AI", "cs.CL"],
            keywords=["tool use", "agent"],
            exclude_keywords=["chemical agent"],
        )

        query = build_search_query(topic)

        self.assertIn("cat:cs.AI", query)
        self.assertIn('all:"tool use"', query)
        self.assertIn("all:agent", query)
        self.assertIn("ANDNOT", query)


if __name__ == "__main__":
    unittest.main()

