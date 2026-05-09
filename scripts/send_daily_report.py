#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os
import re
import shutil
import smtplib
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from datetime import datetime
from email.message import EmailMessage
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_PATH = PROJECT_ROOT / "src"
if str(SRC_PATH) not in sys.path:
    sys.path.insert(0, str(SRC_PATH))

from arxiv_agent.env import load_project_env  # noqa: E402


REPORT_FILES = [
    ("summary", "{date}_summary.md", "智能体论文日报"),
    ("ccf_a", "{date}_ccf_a_summary.md", "CCF A 已发表论文日报"),
]


@dataclass(frozen=True)
class SmtpConfig:
    host: str
    port: int
    username: str
    password: str
    sender: str
    recipients: list[str]
    use_ssl: bool = True
    timeout_seconds: float = 30.0

    @classmethod
    def from_env(cls, env_path: str | Path | None = None, *, to_override: str | None = None) -> "SmtpConfig":
        loaded = load_project_env(env_path)
        host = _env_value("SMTP_HOST", loaded)
        port = int(_env_value("SMTP_PORT", loaded) or "465")
        username = _env_value("SMTP_USER", loaded)
        password = _env_value("SMTP_PASSWORD", loaded)
        sender = _env_value("SMTP_FROM", loaded) or username
        recipients = _split_recipients(to_override or _env_value("SMTP_TO", loaded))
        use_ssl = _env_bool(_env_value("SMTP_SSL", loaded), default=True)
        timeout = float(_env_value("SMTP_TIMEOUT_SECONDS", loaded) or 30.0)
        missing = [
            name
            for name, value in {
                "SMTP_HOST": host,
                "SMTP_USER": username,
                "SMTP_PASSWORD": password,
                "SMTP_FROM/SMTP_USER": sender,
                "SMTP_TO": recipients,
            }.items()
            if not value
        ]
        if missing:
            raise ValueError(f"Missing SMTP config: {', '.join(missing)}")
        return cls(
            host=host,
            port=port,
            username=username,
            password=password,
            sender=sender,
            recipients=recipients,
            use_ssl=use_ssl,
            timeout_seconds=timeout,
        )


def main(argv: list[str] | None = None) -> None:
    args = _parse_args(argv)
    project_root = Path(args.project_root).resolve()
    date = args.date or datetime.now().strftime("%Y%m%d")
    if not args.ignore_start_date and _before_start_date(project_root / ".env", date):
        print(f"Email report for {date} is before EMAIL_REPORT_START_DATE; email skipped.")
        return
    existing_markdown_files = _find_report_markdown(project_root, date)
    if not existing_markdown_files:
        print(f"No daily report markdown files found for {date}; email skipped.")
        return
    markdown_files = (
        existing_markdown_files
        if args.include_empty
        else [path for path in existing_markdown_files if report_has_papers(path)]
    )
    if not markdown_files:
        print(f"No new papers found in daily reports for {date}; email skipped.")
        return

    output_dir = project_root / "data" / "exports" / "email_reports"
    output_dir.mkdir(parents=True, exist_ok=True)
    pdf_paths = [
        convert_markdown_to_pdf(path, output_dir / f"{path.stem}.pdf", keep_tex=args.keep_tex)
        for path in markdown_files
    ]

    subject = args.subject or f"智能体论文日报 · {date}"
    if args.dry_run:
        print(f"Dry run OK for {date}.")
        for pdf_path in pdf_paths:
            print(f"PDF: {pdf_path}")
        return

    smtp_config = SmtpConfig.from_env(project_root / ".env", to_override=args.to)
    send_email(
        smtp_config,
        subject=subject,
        body=_email_body(date, markdown_files, pdf_paths),
        attachments=pdf_paths,
    )
    print(f"Email sent for {date}: {len(pdf_paths)} attachment(s), {len(smtp_config.recipients)} recipient(s).")


def _parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Convert daily Markdown reports to PDF and email them.")
    parser.add_argument("--date", help="Report date in YYYYMMDD. Defaults to today.")
    parser.add_argument("--project-root", default=str(PROJECT_ROOT), help="Project root path.")
    parser.add_argument("--to", default=None, help="Override SMTP_TO recipients, comma or semicolon separated.")
    parser.add_argument("--subject", default=None, help="Override email subject.")
    parser.add_argument("--dry-run", action="store_true", help="Generate PDFs without sending email.")
    parser.add_argument("--include-empty", action="store_true", help="Send reports even when their paper count is zero.")
    parser.add_argument("--ignore-start-date", action="store_true", help="Ignore EMAIL_REPORT_START_DATE from .env.")
    parser.add_argument("--keep-tex", action="store_true", help="Keep generated .tex next to the PDF.")
    return parser.parse_args(argv)


def _find_report_markdown(project_root: Path, date: str) -> list[Path]:
    result: list[Path] = []
    for _kind, pattern, _label in REPORT_FILES:
        path = project_root / pattern.format(date=date)
        if path.exists() and path.stat().st_size > 0:
            result.append(path)
    return result


def report_paper_count(markdown_text: str) -> int | None:
    counts = [
        int(match.group(1))
        for match in re.finditer(
            r"(?:昨日新增论文总数|今日新发表或新匹配 CCF A 论文|新发表或新匹配 CCF A 论文)：\*\*(\d+)\*\*",
            markdown_text,
        )
    ]
    if not counts:
        return None
    return sum(counts)


def report_has_papers(path: Path) -> bool:
    count = report_paper_count(path.read_text(encoding="utf-8"))
    return count is None or count > 0


def _before_start_date(env_path: Path, date: str) -> bool:
    loaded = load_project_env(env_path)
    start_date = _env_value("EMAIL_REPORT_START_DATE", loaded).strip()
    if not start_date:
        return False
    if not re.fullmatch(r"\d{8}", start_date):
        raise ValueError("EMAIL_REPORT_START_DATE must use YYYYMMDD format.")
    return date < start_date


def convert_markdown_to_pdf(markdown_path: Path, output_pdf: Path, *, keep_tex: bool = False) -> Path:
    if shutil.which("xelatex") is None:
        raise RuntimeError("xelatex is required to generate Chinese PDF reports.")
    latex = render_latex_document(markdown_path.read_text(encoding="utf-8"), title=markdown_path.stem)
    output_pdf.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="daily_report_pdf_") as tmpdir:
        build_dir = Path(tmpdir)
        tex_path = build_dir / f"{markdown_path.stem}.tex"
        tex_path.write_text(latex, encoding="utf-8")
        for _ in range(2):
            result = subprocess.run(
                [
                    "xelatex",
                    "-interaction=nonstopmode",
                    "-halt-on-error",
                    f"-output-directory={build_dir}",
                    str(tex_path),
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=120,
                check=False,
            )
            if result.returncode != 0:
                log_path = build_dir / f"{markdown_path.stem}.log"
                log_text = log_path.read_text(encoding="utf-8", errors="replace") if log_path.exists() else ""
                raise RuntimeError(f"xelatex failed for {markdown_path.name}: {result.stderr or log_text[-2000:]}")
        built_pdf = build_dir / f"{markdown_path.stem}.pdf"
        if not built_pdf.exists():
            raise RuntimeError(f"xelatex did not produce {built_pdf.name}.")
        shutil.copy2(built_pdf, output_pdf)
        if keep_tex:
            shutil.copy2(tex_path, output_pdf.with_suffix(".tex"))
    return output_pdf


def render_latex_document(markdown: str, *, title: str = "daily_report") -> str:
    body = markdown_to_latex(markdown)
    return "\n".join(
        [
            r"\documentclass[11pt]{article}",
            r"\usepackage[a4paper,margin=1.8cm]{geometry}",
            r"\usepackage{fontspec}",
            r"\usepackage{xeCJK}",
            r"\usepackage{xcolor}",
            r"\usepackage{xurl}",
            r"\usepackage{hyperref}",
            r"\usepackage{enumitem}",
            r"\usepackage{titlesec}",
            r"\setmainfont{Noto Sans}",
            r"\setCJKmainfont{Noto Sans CJK SC}",
            r"\hypersetup{colorlinks=true,urlcolor=blue,linkcolor=black}",
            r"\setlist[itemize]{leftmargin=1.5em,itemsep=0.2em,topsep=0.2em}",
            r"\linespread{1.08}",
            r"\titleformat{\paragraph}[block]{\normalfont\bfseries}{}{0pt}{}",
            rf"\title{{{_escape_latex(title)}}}",
            r"\date{}",
            r"\begin{document}",
            r"\maketitle",
            body,
            r"\end{document}",
            "",
        ]
    )


def markdown_to_latex(markdown: str) -> str:
    lines: list[str] = []
    in_itemize = False

    def close_list() -> None:
        nonlocal in_itemize
        if in_itemize:
            lines.append(r"\end{itemize}")
            in_itemize = False

    for raw_line in markdown.splitlines():
        line = raw_line.rstrip()
        stripped = line.strip()
        if not stripped:
            close_list()
            lines.append("")
            continue
        if stripped.startswith("<!--") and stripped.endswith("-->"):
            continue
        if stripped in {"---", "***"}:
            close_list()
            lines += [r"\par\noindent\rule{\linewidth}{0.4pt}", ""]
            continue
        if stripped.startswith("- "):
            if not in_itemize:
                lines.append(r"\begin{itemize}")
                in_itemize = True
            lines.append(rf"\item {render_inline(stripped[2:])}")
            continue

        close_list()
        heading = _heading_level(stripped)
        if heading:
            level, text = heading
            command = {
                1: "section",
                2: "subsection",
                3: "subsubsection",
                4: "paragraph",
            }.get(min(level, 4), "paragraph")
            lines.append(rf"\{command}*{{{render_inline(text)}}}")
            continue
        if stripped.startswith(">"):
            quote = stripped.lstrip("> ").strip()
            lines.append(rf"\noindent\textcolor{{gray}}{{{render_inline(quote)}}}")
            continue
        lines.append(rf"\noindent {render_inline(stripped)}\par")

    close_list()
    return "\n".join(lines)


def render_inline(text: str) -> str:
    placeholders: dict[str, str] = {}

    def add_placeholder(value: str) -> str:
        token = f"@@TOKEN{len(placeholders)}@@"
        placeholders[token] = value
        return token

    def replace_code(match: re.Match[str]) -> str:
        return add_placeholder(rf"\texttt{{{_escape_latex(match.group(1))}}}")

    def replace_link(match: re.Match[str]) -> str:
        label = _escape_latex(match.group(1))
        url = _escape_url(match.group(2))
        return add_placeholder(rf"\href{{{url}}}{{{label}}}")

    def replace_url(match: re.Match[str]) -> str:
        return add_placeholder(rf"\url{{{_escape_url(match.group(0))}}}")

    text = re.sub(r"`([^`]+)`", replace_code, text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", replace_link, text)
    text = re.sub(r"https?://[^\s<>()]+", replace_url, text)
    escaped = _escape_latex(text)
    escaped = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", escaped)
    escaped = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"\\emph{\1}", escaped)
    for token, value in placeholders.items():
        escaped = escaped.replace(token, value)
    return escaped


def send_email(config: SmtpConfig, *, subject: str, body: str, attachments: list[Path]) -> None:
    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = config.sender
    message["To"] = ", ".join(config.recipients)
    message.set_content(body)
    for path in attachments:
        message.add_attachment(
            path.read_bytes(),
            maintype="application",
            subtype="pdf",
            filename=path.name,
        )
    if config.use_ssl:
        with smtplib.SMTP_SSL(config.host, config.port, timeout=config.timeout_seconds) as smtp:
            smtp.login(config.username, config.password)
            smtp.send_message(message)
    else:
        with smtplib.SMTP(config.host, config.port, timeout=config.timeout_seconds) as smtp:
            smtp.starttls()
            smtp.login(config.username, config.password)
            smtp.send_message(message)


def _email_body(date: str, markdown_files: list[Path], pdf_paths: list[Path]) -> str:
    names = "\n".join(f"- {path.name}" for path in markdown_files)
    pdf_names = "\n".join(f"- {path.name}" for path in pdf_paths)
    return (
        f"智能体论文日报 {date} 已生成，PDF 附件随邮件发送。\n\n"
        f"Markdown 来源：\n{names}\n\n"
        f"PDF 附件：\n{pdf_names}\n"
    )


def _heading_level(line: str) -> tuple[int, str] | None:
    match = re.match(r"^(#{1,6})\s+(.+)$", line)
    if not match:
        return None
    return len(match.group(1)), match.group(2).strip()


def _escape_latex(value: str) -> str:
    replacements = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }
    return "".join(replacements.get(char, char) for char in value)


def _escape_url(value: str) -> str:
    return value.replace("\\", "/").replace("{", "%7B").replace("}", "%7D")


def _env_value(key: str, loaded: dict[str, str]) -> str:
    return os.environ.get(key) or loaded.get(key, "")


def _env_bool(value: str, *, default: bool) -> bool:
    if not value:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _split_recipients(value: str) -> list[str]:
    return [item.strip() for item in re.split(r"[,;]", value or "") if item.strip()]


if __name__ == "__main__":
    main()
