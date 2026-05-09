import json
import tempfile
from datetime import UTC, datetime, timedelta
from pathlib import Path
import unittest
from unittest.mock import patch

from arxiv_agent.batch_runner import run_slow_batch
from arxiv_agent.models import AppConfig, RunStats, TopicConfig


class SlowBatchRunnerTest(unittest.TestCase):
    def test_respects_persisted_cooldown_without_network_run(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            base = Path(tmpdir)
            state_path = base / "slow_batch_state.json"
            cooldown_until = datetime.now(UTC) + timedelta(hours=1)
            state_path.write_text(
                json.dumps(
                    {
                        "next_topic_index": 0,
                        "cooldown_until": cooldown_until.isoformat(),
                        "history": [],
                    }
                ),
                encoding="utf-8",
            )
            config = AppConfig(
                topics=[
                    TopicConfig(
                        name="self_evolving_agents",
                        storage_dir="self_evolving_agents",
                        keywords=["self-evolving agent"],
                    )
                ],
                index_path=str(base / "index"),
                paper_store_path=str(base / "data"),
                export_path=str(base / "exports"),
            )

            result = run_slow_batch(config, state_path=state_path)

            self.assertEqual(result.status, "cooldown")
            self.assertIsNone(result.topic)
            self.assertEqual(result.cooldown_until, cooldown_until.isoformat())

    def test_success_persists_short_cooldown_and_advances_topic(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            base = Path(tmpdir)
            state_path = base / "slow_batch_state.json"
            config = AppConfig(
                topics=[
                    TopicConfig(name="agentic_rl_agents", storage_dir="agentic_rl_agents"),
                    TopicConfig(name="self_evolving_agents", storage_dir="self_evolving_agents"),
                ],
                index_path=str(base / "index"),
                paper_store_path=str(base / "data"),
                export_path=str(base / "exports"),
            )

            with patch("arxiv_agent.batch_runner.AgentRunner") as runner_class:
                runner_class.return_value.run.return_value = RunStats(fetched=1, inserted=1)
                result = run_slow_batch(
                    config,
                    state_path=state_path,
                    success_cooldown_seconds=60,
                )

            state = json.loads(state_path.read_text(encoding="utf-8"))
            self.assertEqual(result.status, "success")
            self.assertEqual(result.topic, "agentic_rl_agents")
            self.assertEqual(state["next_topic_index"], 1)
            self.assertIsNotNone(state["cooldown_until"])


if __name__ == "__main__":
    unittest.main()
