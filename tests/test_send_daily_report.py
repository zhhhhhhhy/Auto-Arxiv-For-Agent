import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.send_daily_report import (
    SmtpConfig,
    _before_start_date,
    _find_report_markdown,
    markdown_to_latex,
    report_has_papers,
    report_paper_count,
    render_inline,
)


class SendDailyReportTest(unittest.TestCase):
    def test_find_report_markdown_prefers_existing_daily_files(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            (root / "20260509_summary.md").write_text("# daily\n", encoding="utf-8")

            files = _find_report_markdown(root, "20260509")

        self.assertEqual([path.name for path in files], ["20260509_summary.md"])

    def test_report_count_detects_empty_and_non_empty_reports(self):
        self.assertEqual(report_paper_count("昨日新增论文总数：**0** 篇"), 0)
        self.assertEqual(report_paper_count("今日新发表或新匹配 CCF A 论文：**2** 篇"), 2)
        self.assertEqual(
            report_paper_count(
                "昨日新增论文总数：**0** 篇\n新发表或新匹配 CCF A 论文：**3** 篇"
            ),
            3,
        )

    def test_report_has_papers_skips_zero_count_report(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            empty = Path(tmpdir) / "empty.md"
            non_empty = Path(tmpdir) / "non_empty.md"
            empty.write_text("昨日新增论文总数：**0** 篇\n", encoding="utf-8")
            non_empty.write_text("昨日新增论文总数：**1** 篇\n", encoding="utf-8")

            self.assertFalse(report_has_papers(empty))
            self.assertTrue(report_has_papers(non_empty))

    def test_start_date_skips_dates_before_threshold(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            env_path = Path(tmpdir) / ".env"
            env_path.write_text("EMAIL_REPORT_START_DATE=20260510\n", encoding="utf-8")
            with patch.dict(os.environ, {}, clear=True):
                self.assertTrue(_before_start_date(env_path, "20260509"))
                self.assertFalse(_before_start_date(env_path, "20260510"))

    def test_smtp_config_loads_qq_settings_from_env_file(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            env_path = Path(tmpdir) / ".env"
            env_path.write_text(
                "\n".join(
                    [
                        "SMTP_HOST=smtp.qq.com",
                        "SMTP_PORT=465",
                        "SMTP_USER=sender@qq.com",
                        "SMTP_PASSWORD=fake-auth-code",
                        "SMTP_FROM=sender@qq.com",
                        "SMTP_TO=a@example.com,b@example.com",
                        "SMTP_SSL=true",
                    ]
                ),
                encoding="utf-8",
            )
            with patch.dict(os.environ, {}, clear=True):
                config = SmtpConfig.from_env(env_path)

        self.assertEqual(config.host, "smtp.qq.com")
        self.assertEqual(config.port, 465)
        self.assertEqual(config.recipients, ["a@example.com", "b@example.com"])
        self.assertTrue(config.use_ssl)

    def test_markdown_to_latex_handles_chinese_headings_and_links(self):
        latex = markdown_to_latex(
            "\n".join(
                [
                    "# 智能体论文日报",
                    "",
                    "- **正式发表时间**: 2026-05-01",
                    "- PDF: https://example.org/a_b.pdf",
                    "",
                    "这是 `Agent` 摘要。",
                ]
            )
        )

        self.assertIn(r"\section*{智能体论文日报}", latex)
        self.assertIn(r"\textbf{正式发表时间}", latex)
        self.assertIn(r"\url{https://example.org/a_b.pdf}", latex)
        self.assertIn(r"\texttt{Agent}", latex)

    def test_render_inline_escapes_latex_special_characters(self):
        rendered = render_inline("A_B & **strong**")

        self.assertIn(r"A\_B", rendered)
        self.assertIn(r"\&", rendered)
        self.assertIn(r"\textbf{strong}", rendered)


if __name__ == "__main__":
    unittest.main()
