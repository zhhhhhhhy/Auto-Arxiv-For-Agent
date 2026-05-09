from __future__ import annotations

import argparse
import logging
from dataclasses import replace
from pathlib import Path

from .batch_runner import run_slow_batch
from .ccf_config import load_ccf_journals
from .ccf_runner import CcfJournalRunner
from .config import load_config
from .exporter import export_rows_to_markdown
from .qwen_client import QwenConfig
from .runner import AgentRunner
from .storage import Storage


def main(argv: list[str] | None = None) -> None:
    subcommand_common = argparse.ArgumentParser(add_help=False)
    _add_common_args(subcommand_common, suppress_defaults=True)

    parser = argparse.ArgumentParser(
        prog="arxiv-agent",
        description="Collect arXiv papers focused on intelligent agent research.",
    )
    _add_common_args(parser, suppress_defaults=False)

    subparsers = parser.add_subparsers(dest="command", required=True)

    init_parser = subparsers.add_parser(
        "init-store",
        parents=[subcommand_common],
        help="Initialize the project-local file store.",
    )
    init_parser.set_defaults(func=_cmd_init_store)

    run_parser = subparsers.add_parser(
        "run",
        parents=[subcommand_common],
        help="Fetch and archive Agent papers.",
    )
    run_parser.add_argument(
        "--topic",
        action="append",
        help="Topic name to run. Can be provided multiple times.",
    )
    run_parser.add_argument(
        "--max-results",
        type=int,
        default=None,
        help="Max results per topic for this run.",
    )
    run_parser.add_argument(
        "--days",
        type=int,
        default=None,
        help="Only keep papers published or updated within this many days.",
    )
    run_parser.add_argument(
        "--rate-limit-seconds",
        type=float,
        default=None,
        help="Override seconds between arXiv requests. Must be at least 3.",
    )
    run_parser.add_argument(
        "--page-size",
        type=int,
        default=None,
        help="Override arXiv API page size for this run.",
    )
    run_parser.set_defaults(func=_cmd_run)

    batch_parser = subparsers.add_parser(
        "batch-run",
        parents=[subcommand_common],
        help="Run one small slow crawl batch and persist cooldown state.",
    )
    batch_parser.add_argument(
        "--topic",
        action="append",
        help="Topic pool for slow batching. Can be provided multiple times.",
    )
    batch_parser.add_argument(
        "--batch-size",
        type=int,
        default=2,
        help="Max results for this one-topic batch.",
    )
    batch_parser.add_argument(
        "--days",
        type=int,
        default=365,
        help="Only keep papers published or updated within this many days.",
    )
    batch_parser.add_argument(
        "--rate-limit-seconds",
        type=float,
        default=300.0,
        help="Seconds between arXiv requests for this batch.",
    )
    batch_parser.add_argument(
        "--page-size",
        type=int,
        default=None,
        help="arXiv API page size for this batch. Defaults to batch size.",
    )
    batch_parser.add_argument(
        "--cooldown-seconds",
        type=int,
        default=21600,
        help="Cooldown to persist after a failed batch.",
    )
    batch_parser.add_argument(
        "--success-cooldown-seconds",
        type=int,
        default=300,
        help="Cooldown to persist after a successful batch before the next batch may start.",
    )
    batch_parser.add_argument(
        "--state-path",
        default=None,
        help="Path to slow batch state JSON. Defaults to data/index/slow_batch_state.json.",
    )
    batch_parser.set_defaults(func=_cmd_batch_run)

    export_parser = subparsers.add_parser(
        "export",
        parents=[subcommand_common],
        help="Export recent papers to Markdown.",
    )
    export_parser.add_argument("--limit", type=int, default=30)
    export_parser.add_argument("--output", default=None)
    export_parser.set_defaults(func=_cmd_export)

    ccf_journal_parser = subparsers.add_parser(
        "ccf-journal-run",
        parents=[subcommand_common],
        help="Fetch recent CCF A journal papers and archive Agent-related ones.",
    )
    ccf_journal_parser.add_argument(
        "--ccf-config",
        default="config/ccf_a_journals.toml",
        help="Path to CCF A journal TOML config.",
    )
    ccf_journal_parser.add_argument(
        "--days",
        type=int,
        default=90,
        help="Publication-date rolling window in days.",
    )
    ccf_journal_parser.add_argument(
        "--max-results-per-journal",
        type=int,
        default=100,
        help="Maximum OpenAlex works to fetch per journal.",
    )
    ccf_journal_parser.set_defaults(func=_cmd_ccf_journal_run)

    ccf_match_parser = subparsers.add_parser(
        "ccf-match-run",
        parents=[subcommand_common],
        help="Match existing arXiv papers against CCF A journal publications.",
    )
    ccf_match_parser.add_argument(
        "--ccf-config",
        default="config/ccf_a_journals.toml",
        help="Path to CCF A journal TOML config.",
    )
    ccf_match_parser.add_argument(
        "--lookback-years",
        type=int,
        default=2,
        help="Only scan existing papers updated or published within this many years.",
    )
    ccf_match_parser.add_argument(
        "--batch-size",
        type=int,
        default=250,
        help="Maximum existing papers to scan in one run.",
    )
    ccf_match_parser.set_defaults(func=_cmd_ccf_match_run)

    qwen_parser = subparsers.add_parser(
        "check-qwen-config",
        parents=[subcommand_common],
        help="Check local Qwen/DashScope model configuration without calling the API.",
    )
    qwen_parser.add_argument(
        "--env-file",
        default=None,
        help="Path to the local env file. Defaults to .env, with .venv file fallback.",
    )
    qwen_parser.set_defaults(func=_cmd_check_qwen_config)

    args = parser.parse_args(argv)
    logging.basicConfig(
        level=getattr(logging, args.log_level),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    args.func(args)


def _add_common_args(parser: argparse.ArgumentParser, suppress_defaults: bool) -> None:
    config_default = argparse.SUPPRESS if suppress_defaults else "config/agent_topics.example.toml"
    log_default = argparse.SUPPRESS if suppress_defaults else "INFO"
    parser.add_argument(
        "--config",
        default=config_default,
        help="Path to TOML/JSON/YAML config file.",
    )
    parser.add_argument(
        "--log-level",
        default=log_default,
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logging verbosity.",
    )


def _cmd_init_store(args: argparse.Namespace) -> None:
    config = load_config(args.config)
    storage = Storage(config.index_path)
    try:
        storage.init_schema()
    finally:
        storage.close()
    print(f"Initialized file store index: {config.index_path}")


def _cmd_run(args: argparse.Namespace) -> None:
    config = load_config(args.config)
    config = _apply_run_overrides(config, args)
    runner = AgentRunner(config)
    stats = runner.run(topic_names=args.topic, max_results=args.max_results, days=args.days)
    print(
        "Run complete: "
        f"fetched={stats.fetched}, inserted={stats.inserted}, updated={stats.updated}, "
        f"skipped={stats.skipped}, filtered={stats.filtered}, failed={stats.failed}, "
        f"summarized={stats.summarized}, stored_files={stats.stored_files}"
    )


def _cmd_batch_run(args: argparse.Namespace) -> None:
    config = load_config(args.config)
    result = run_slow_batch(
        config,
        topic_names=args.topic,
        batch_size=args.batch_size,
        days=args.days,
        rate_limit_seconds=args.rate_limit_seconds,
        page_size=args.page_size,
        cooldown_seconds=args.cooldown_seconds,
        success_cooldown_seconds=args.success_cooldown_seconds,
        state_path=args.state_path,
    )
    print(f"Batch status: {result.status}")
    print(f"Topic: {result.topic or 'none'}")
    print(f"State: {result.state_path}")
    print(result.message)
    if result.stats is not None:
        print(
            "Stats: "
            f"fetched={result.stats.fetched}, inserted={result.stats.inserted}, "
            f"updated={result.stats.updated}, skipped={result.stats.skipped}, "
            f"filtered={result.stats.filtered}, failed={result.stats.failed}, "
            f"summarized={result.stats.summarized}, stored_files={result.stats.stored_files}"
        )
    if result.error:
        print(f"Error: {result.error}")


def _cmd_export(args: argparse.Namespace) -> None:
    config = load_config(args.config)
    output = args.output or str(Path(config.export_path) / "recent_agent_papers.md")
    storage = Storage(config.index_path)
    try:
        storage.init_schema()
        path = export_rows_to_markdown(storage.recent_papers(limit=args.limit), output)
    finally:
        storage.close()
    print(f"Exported: {path}")


def _cmd_ccf_journal_run(args: argparse.Namespace) -> None:
    config = load_config(args.config)
    journals = load_ccf_journals(args.ccf_config)
    runner = CcfJournalRunner(config, journals)
    stats = runner.run_journal_collection(
        days=args.days,
        max_results_per_journal=args.max_results_per_journal,
    )
    print(
        "CCF journal run complete: "
        f"fetched={stats.fetched}, matched_existing={stats.matched_existing}, "
        f"inserted={stats.inserted}, updated={stats.updated}, skipped={stats.skipped}, "
        f"filtered={stats.filtered}, failed={stats.failed}, reviewed={stats.reviewed}, "
        f"stored_files={stats.stored_files}"
    )


def _cmd_ccf_match_run(args: argparse.Namespace) -> None:
    config = load_config(args.config)
    journals = load_ccf_journals(args.ccf_config)
    runner = CcfJournalRunner(config, journals)
    stats = runner.run_match_existing(
        lookback_years=args.lookback_years,
        batch_size=args.batch_size,
    )
    print(
        "CCF match run complete: "
        f"matched_existing={stats.matched_existing}, skipped={stats.skipped}, "
        f"failed={stats.failed}, reviewed={stats.reviewed}"
    )


def _cmd_check_qwen_config(args: argparse.Namespace) -> None:
    config = QwenConfig.from_env(args.env_file)
    print("Qwen config OK")
    print(f"Model: {config.model}")
    print(f"Base URL: {config.base_url}")
    print(f"Env file: {config.env_path or 'process environment'}")
    print("API key: configured")


def _apply_run_overrides(config, args: argparse.Namespace):
    changes = {}
    if args.rate_limit_seconds is not None:
        if args.rate_limit_seconds < 3.0:
            raise ValueError("--rate-limit-seconds must be at least 3")
        changes["rate_limit_seconds"] = args.rate_limit_seconds
    if args.page_size is not None:
        if args.page_size <= 0:
            raise ValueError("--page-size must be greater than 0")
        changes["page_size"] = args.page_size
    if not changes:
        return config
    return replace(config, **changes)


if __name__ == "__main__":
    main()
