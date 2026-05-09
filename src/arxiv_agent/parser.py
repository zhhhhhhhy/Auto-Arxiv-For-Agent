from __future__ import annotations

import re
import xml.etree.ElementTree as ET

from .models import FeedResult, Paper

ATOM_NS = "{http://www.w3.org/2005/Atom}"
ARXIV_NS = "{http://arxiv.org/schemas/atom}"
OPENSEARCH_NS = "{http://a9.com/-/spec/opensearch/1.1/}"


class ParseError(ValueError):
    """Raised when an arXiv Atom feed cannot be parsed."""


def parse_feed(xml_text: str) -> FeedResult:
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError as exc:
        raise ParseError(f"Invalid Atom XML: {exc}") from exc

    total_results = _parse_int(root.findtext(f"{OPENSEARCH_NS}totalResults"))
    papers = [_parse_entry(entry) for entry in root.findall(f"{ATOM_NS}entry")]
    return FeedResult(papers=papers, total_results=total_results)


def _parse_entry(entry: ET.Element) -> Paper:
    abstract_url = _clean(entry.findtext(f"{ATOM_NS}id"))
    raw_id, canonical_id, version = _extract_arxiv_id(abstract_url)

    links = entry.findall(f"{ATOM_NS}link")
    pdf_url = None
    for link in links:
        title = link.attrib.get("title", "")
        mime_type = link.attrib.get("type", "")
        if title == "pdf" or mime_type == "application/pdf":
            pdf_url = link.attrib.get("href")
            break

    categories = [
        item.attrib["term"]
        for item in entry.findall(f"{ATOM_NS}category")
        if item.attrib.get("term")
    ]
    primary_node = entry.find(f"{ARXIV_NS}primary_category")
    primary_category = primary_node.attrib.get("term") if primary_node is not None else None

    authors = [
        _clean(author.findtext(f"{ATOM_NS}name"))
        for author in entry.findall(f"{ATOM_NS}author")
    ]
    authors = [author for author in authors if author]

    return Paper(
        arxiv_id=canonical_id,
        raw_id=raw_id,
        version=version,
        title=_clean(entry.findtext(f"{ATOM_NS}title")) or canonical_id,
        abstract=_clean(entry.findtext(f"{ATOM_NS}summary")) or "",
        authors=authors,
        categories=categories,
        primary_category=primary_category,
        published=_clean(entry.findtext(f"{ATOM_NS}published")),
        updated=_clean(entry.findtext(f"{ATOM_NS}updated")),
        abstract_url=abstract_url,
        pdf_url=pdf_url,
        doi=_clean(entry.findtext(f"{ARXIV_NS}doi")),
        journal_ref=_clean(entry.findtext(f"{ARXIV_NS}journal_ref")),
        comment=_clean(entry.findtext(f"{ARXIV_NS}comment")),
    )


def _extract_arxiv_id(abstract_url: str | None) -> tuple[str, str, str | None]:
    if not abstract_url:
        raise ParseError("Entry does not contain an arXiv id URL.")
    raw_id = abstract_url.rstrip("/").split("/abs/")[-1]
    match = re.match(r"(?P<canonical>.+?)v(?P<version>\d+)$", raw_id)
    if match:
        return raw_id, match.group("canonical"), match.group("version")
    return raw_id, raw_id, None


def _clean(value: str | None) -> str | None:
    if value is None:
        return None
    return re.sub(r"\s+", " ", value).strip()


def _parse_int(value: str | None) -> int | None:
    if value is None:
        return None
    try:
        return int(value.strip())
    except ValueError:
        return None

