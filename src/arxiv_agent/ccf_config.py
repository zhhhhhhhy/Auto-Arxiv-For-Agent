from __future__ import annotations

import tomllib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


class CcfConfigError(ValueError):
    """Raised when the CCF journal config is invalid."""


@dataclass(frozen=True)
class CcfJournal:
    abbr: str
    full_name: str
    area: str
    tier: str
    dblp_url: str
    openalex_source_id: str
    issn_l: str
    aliases: list[str] = field(default_factory=list)


def load_ccf_journals(path: str | Path) -> list[CcfJournal]:
    config_path = Path(path)
    if not config_path.exists():
        raise CcfConfigError(f"CCF journal config does not exist: {config_path}")
    with config_path.open("rb") as fh:
        raw = tomllib.load(fh)
    journals = [_parse_journal(item) for item in raw.get("journals", [])]
    if not journals:
        raise CcfConfigError("CCF journal config must define at least one journal.")
    _validate_unique(journals)
    return journals


def _parse_journal(raw: dict[str, Any]) -> CcfJournal:
    tier = _required_str(raw, "tier").upper()
    if tier != "A":
        raise CcfConfigError("Only CCF A journals are allowed in this config.")
    source_id = _required_str(raw, "openalex_source_id")
    if not source_id.startswith("https://openalex.org/S"):
        raise CcfConfigError("openalex_source_id must be a full OpenAlex source URL.")
    return CcfJournal(
        abbr=_required_str(raw, "abbr"),
        full_name=_required_str(raw, "full_name"),
        area=_required_str(raw, "area"),
        tier=tier,
        dblp_url=_required_str(raw, "dblp_url"),
        openalex_source_id=source_id,
        issn_l=_required_str(raw, "issn_l"),
        aliases=_as_str_list(raw.get("aliases", []), "aliases"),
    )


def _validate_unique(journals: list[CcfJournal]) -> None:
    seen_abbr: set[str] = set()
    seen_source: set[str] = set()
    for journal in journals:
        abbr_key = journal.abbr.lower()
        if abbr_key in seen_abbr:
            raise CcfConfigError(f"Duplicate CCF journal abbr: {journal.abbr}")
        seen_abbr.add(abbr_key)
        if journal.openalex_source_id in seen_source:
            raise CcfConfigError(f"Duplicate OpenAlex source id: {journal.openalex_source_id}")
        seen_source.add(journal.openalex_source_id)


def _required_str(raw: dict[str, Any], key: str) -> str:
    value = raw.get(key)
    if not isinstance(value, str) or not value.strip():
        raise CcfConfigError(f"Missing required string field: {key}")
    return value.strip()


def _as_str_list(value: Any, field_name: str) -> list[str]:
    if value is None:
        return []
    if not isinstance(value, list):
        raise CcfConfigError(f"{field_name} must be a list of strings.")
    result: list[str] = []
    for item in value:
        if not isinstance(item, str) or not item.strip():
            raise CcfConfigError(f"{field_name} must contain only non-empty strings.")
        result.append(item.strip())
    return result
