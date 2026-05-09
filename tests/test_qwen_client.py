import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from arxiv_agent.config import ConfigError
from arxiv_agent.env import load_env_file
from arxiv_agent.qwen_client import QwenConfig


class QwenConfigTest(unittest.TestCase):
    def test_loads_qwen_config_from_env_file(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            env_path = Path(tmpdir) / ".env"
            env_path.write_text(
                "\n".join(
                    [
                        "DASHSCOPE_API_KEY=fake-key",
                        "QWEN_MODEL=qwen-turbo",
                        "QWEN_BASE_URL=https://example.test/v1",
                    ]
                ),
                encoding="utf-8",
            )

            with patch.dict(os.environ, {}, clear=True):
                config = QwenConfig.from_env(env_path)

        self.assertEqual(config.api_key, "fake-key")
        self.assertEqual(config.model, "qwen-turbo")
        self.assertEqual(config.base_url, "https://example.test/v1")
        self.assertEqual(config.env_path, str(env_path))

    def test_missing_api_key_raises_config_error(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            env_path = Path(tmpdir) / ".env"
            env_path.write_text("QWEN_MODEL=qwen-plus\n", encoding="utf-8")

            with patch.dict(os.environ, {}, clear=True):
                with self.assertRaises(ConfigError):
                    QwenConfig.from_env(env_path)

    def test_env_file_does_not_override_existing_environment_by_default(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            env_path = Path(tmpdir) / ".env"
            env_path.write_text("DASHSCOPE_API_KEY=file-key\n", encoding="utf-8")

            with patch.dict(os.environ, {"DASHSCOPE_API_KEY": "process-key"}, clear=True):
                loaded = load_env_file(env_path)
                config = QwenConfig.from_env(env_path)

        self.assertEqual(loaded["DASHSCOPE_API_KEY"], "file-key")
        self.assertEqual(config.api_key, "process-key")


if __name__ == "__main__":
    unittest.main()
