from datetime import datetime
from typing import Dict, List, Any


def parse_date(date_str: str) -> datetime:
    """Parse various date formats to datetime object."""
    formats = [
        "%Y-%m-%d",
        "%Y/%m/%d",
        "%Y %b %d",
        "%Y %B %d",
    ]

    for fmt in formats:
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            continue

    return datetime.now()


def deduplicate_papers(existing_ids: set, new_papers: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Remove papers that already exist in the database."""
    return [paper for paper in new_papers if paper['paper_id'] not in existing_ids]


def truncate_text(text: str, max_length: int = 500) -> str:
    """Truncate text to specified length while preserving word boundaries."""
    if len(text) <= max_length:
        return text

    truncated = text[:max_length].rsplit(' ', 1)[0]
    return truncated + "..."


def extract_keywords(mesh_terms: List[str], max_keywords: int = 10) -> List[str]:
    """Extract and clean MeSH terms for use as keywords."""
    keywords = []
    for term in mesh_terms[:max_keywords]:
        cleaned = term.strip().replace('*', '')
        if cleaned:
            keywords.append(cleaned)
    return keywords
