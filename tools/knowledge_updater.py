"""
knowledge_updater.py — Skill 224: therapeutic-sound-space-design
Crawl pipeline: fetches latest papers + news from ArXiv, Semantic Scholar,
PubMed RSS, and journal feeds → scores with composite algorithm → deduplicates
via SHA256 → appends new entries to SECOND-KNOWLEDGE-BRAIN.md.

Reads configuration from config.yaml (project root).

Dependencies: pip install pyyaml requests feedparser python-dateutil
Usage:
    python tools/knowledge_updater.py [--dry-run] [--news-only] [--keywords ...] [--config path/to/config.yaml]
"""
import argparse
import hashlib
import logging
import math
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError:
    yaml = None

try:
    import requests
except ImportError:
    requests = None

try:
    import feedparser
except ImportError:
    feedparser = None

try:
    from dateutil import parser as dateutil_parser
except ImportError:
    dateutil_parser = None

# ---- Paths ----
TOOL_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = TOOL_DIR.parent
BRAIN_PATH = PROJECT_ROOT / "SECOND-KNOWLEDGE-BRAIN.md"
DEFAULT_CONFIG_PATH = PROJECT_ROOT / "config" / "knowledge.yaml"

# ---- Logging ----
LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(exist_ok=True)

logger = logging.getLogger("knowledge_updater")


def setup_logging(level: str = "INFO") -> None:
    """Configure structured logging to file and console."""
    log_file = LOG_DIR / f"knowledge_update_{datetime.now().strftime('%Y%m%d')}.log"
    fmt = logging.Formatter(
        "[%(asctime)s] [%(levelname)-7s] %(message)s", datefmt="%Y-%m-%d %H:%M:%S"
    )

    fh = logging.FileHandler(str(log_file), encoding="utf-8")
    fh.setFormatter(fmt)
    fh.setLevel(logging.DEBUG)

    ch = logging.StreamHandler(sys.stdout)
    ch.setFormatter(fmt)
    ch.setLevel(getattr(logging, level.upper(), logging.INFO))

    logger.handlers.clear()
    logger.addHandler(fh)
    logger.addHandler(ch)
    logger.setLevel(logging.DEBUG)


def load_config(config_path: Path | None = None) -> dict[str, Any]:
    """Load configuration from YAML file, falling back to inline defaults."""
    path = config_path or DEFAULT_CONFIG_PATH

    default_config: dict[str, Any] = {
        "knowledge_config": {
            "domain": "Therapeutic Sound-Space Design & Applied Psychoacoustics",
            "keywords": [
                "music therapy", "binaural beats", "psychoacoustics",
                "room acoustics", "spatial audio", "HRV music",
                "sound frequency", "therapeutic soundscape"
            ],
            "arxiv_categories": ["q-bio.NC", "physics.med-ph", "cs.SD", "cs.HC"],
            "arxiv_base": "https://export.arxiv.org/api/query",
            "semantic_scholar_base": "https://api.semanticscholar.org/graph/v1/paper/search",
            "rss_feeds": [],
            "scoring_weights": {"recency": 0.4, "keyword_relevance": 0.4, "citation_count": 0.2},
            "max_results_per_source": 15,
            "max_new_entries_per_run": 25,
        },
        "pipeline": {
            "request_timeout": 30,
            "retry_max": 3,
            "retry_base_delay": 2.0,
            "rate_limit_delay": 1.0,
            "staleness_threshold_days": 730,
        },
    }

    if yaml is None:
        logger.warning("PyYAML not installed. Using default config. Install with: pip install pyyaml")
        return default_config

    if not path.exists():
        logger.warning(f"Config file not found: {path}. Using default config.")
        return default_config

    try:
        with open(path, "r", encoding="utf-8") as f:
            loaded = yaml.safe_load(f) or {}
        merged = _deep_merge(default_config, loaded)
        logger.info(f"Loaded config from {path}")
        return merged
    except Exception as e:
        logger.error(f"Failed to load config: {e}. Using default config.")
        return default_config


def _deep_merge(base: dict, override: dict) -> dict:
    """Recursively merge override into base."""
    result = base.copy()
    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = value
    return result


def fetch_with_retry(
    url: str,
    params: dict | None = None,
    max_retries: int = 3,
    base_delay: float = 2.0,
    timeout: int = 30,
) -> requests.Response | None:
    """HTTP GET with exponential backoff retry."""
    if requests is None:
        logger.error("requests library not installed")
        return None
    for attempt in range(max_retries):
        try:
            if attempt > 0:
                delay = base_delay * (2 ** attempt)
                logger.debug(f"Retry attempt {attempt + 1}/{max_retries}, sleeping {delay:.1f}s")
                time.sleep(delay)
            resp = requests.get(url, params=params or {}, timeout=timeout)
            if resp.status_code == 429:
                logger.warning(f"429 Too Many Requests (attempt {attempt + 1})")
                if attempt < max_retries - 1:
                    time.sleep(base_delay * (2 ** (attempt + 1)))
                    continue
                return None
            if resp.status_code >= 500:
                logger.warning(f"Server error {resp.status_code} (attempt {attempt + 1})")
                if attempt < max_retries - 1:
                    continue
                return None
            resp.raise_for_status()
            return resp
        except requests.exceptions.Timeout:
            logger.warning(f"Request timeout (attempt {attempt + 1})")
        except requests.exceptions.ConnectionError:
            logger.warning(f"Connection error (attempt {attempt + 1})")
        except Exception as ex:
            logger.warning(f"Request failed (attempt {attempt + 1}): {ex}")
            if attempt < max_retries - 1:
                time.sleep(base_delay)
            else:
                return None
    return None


def compute_hash(identifier: str) -> str:
    """Compute SHA256 hash of a normalized identifier for dedup."""
    return hashlib.sha256(identifier.strip().lower().encode()).hexdigest()


def load_existing_hashes() -> set[str]:
    """Extract all DOI/URL hashes from the knowledge base."""
    if not BRAIN_PATH.exists():
        return set()
    hashes: set[str] = set()
    content = BRAIN_PATH.read_text(encoding="utf-8")
    for m in re.finditer(r"\*\*DOI/URL:\*\*\s*(\S+)", content):
        hashes.add(compute_hash(m.group(1)))
    return hashes


def score_entry(
    entry: dict,
    keywords: list[str],
    now: datetime,
    weights: dict[str, float],
) -> float:
    """Composite scoring: recency + keyword relevance + citation count."""
    pub = entry.get("published_date")
    recency = 0.0
    if pub:
        try:
            days = (now - pub).days
            recency = max(0.0, 1.0 - days / 730.0)
        except Exception:
            recency = 0.0

    text = ((entry.get("title") or "") + " " + (entry.get("abstract") or "")).lower()
    hits = sum(1 for kw in keywords if kw.lower() in text)
    relevance = min(hits / max(len(keywords), 1), 1.0)

    cit = entry.get("citation_count", 0) or 0
    cit_score = min(math.log1p(cit) / math.log1p(1000), 1.0)

    score = (
        recency * weights.get("recency", 0.4)
        + relevance * weights.get("keyword_relevance", 0.4)
        + cit_score * weights.get("citation_count", 0.2)
    )
    return round(score * 10.0, 2)


def fetch_arxiv(keywords: list[str], categories: list[str], base_url: str, max_results: int) -> list[dict]:
    """Fetch papers from ArXiv API."""
    if requests is None:
        logger.warning("requests library not installed — skipping ArXiv")
        return []
    if not categories:
        logger.info("No ArXiv categories configured — skipping ArXiv")
        return []

    cat_query = " OR ".join(f"cat:{c}" for c in categories)
    kw_query = " OR ".join(f'"{k}"' for k in keywords[:5])
    query = f"({cat_query}) AND ({kw_query})"

    resp = fetch_with_retry(base_url, {
        "search_query": query,
        "sortBy": "submittedDate",
        "sortOrder": "descending",
        "max_results": max_results,
    })
    if resp is None:
        return []

    import xml.etree.ElementTree as ET
    ns = {"atom": "http://www.w3.org/2005/Atom"}
    try:
        root = ET.fromstring(resp.content)
    except ET.ParseError as e:
        logger.error(f"Failed to parse ArXiv XML: {e}")
        return []

    out = []
    for entry_elem in root.findall("atom:entry", ns):
        t = entry_elem.find("atom:title", ns)
        s = entry_elem.find("atom:summary", ns)
        i = entry_elem.find("atom:id", ns)
        p = entry_elem.find("atom:published", ns)

        title = (t.text or "").strip().replace("\n", " ") if t is not None else ""
        url = (i.text or "").strip() if i is not None else ""
        if not title or not url:
            continue

        pub = None
        if p is not None and dateutil_parser:
            try:
                pub = dateutil_parser.parse(p.text).replace(tzinfo=None)
            except Exception:
                pass

        authors = [
            a.find("atom:name", ns).text
            for a in entry_elem.findall("atom:author", ns)
            if a.find("atom:name", ns) is not None
        ][:5]

        out.append({
            "title": title,
            "authors": authors or ["Unknown"],
            "year": pub.year if pub else datetime.now().year,
            "venue": "ArXiv",
            "doi_or_url": url,
            "abstract": (s.text or "")[:500] if s is not None else "",
            "published_date": pub,
            "citation_count": 0,
            "source": "arxiv",
        })

    logger.info(f"ArXiv: fetched {len(out)} papers")
    return out


def fetch_semantic_scholar(keywords: list[str], base_url: str, max_results: int) -> list[dict]:
    """Fetch papers from Semantic Scholar API."""
    if requests is None:
        logger.warning("requests library not installed — skipping Semantic Scholar")
        return []

    query = " ".join(keywords[:4])
    resp = fetch_with_retry(base_url, {
        "query": query,
        "fields": "title,authors,year,venue,externalIds,abstract,citationCount,publicationDate",
        "limit": max_results,
    })
    if resp is None:
        return []

    try:
        data = resp.json()
    except ValueError as e:
        logger.error(f"Failed to parse Semantic Scholar JSON: {e}")
        return []

    out = []
    for paper in data.get("data", []):
        title = paper.get("title", "")
        if not title:
            continue

        year = paper.get("year") or datetime.now().year
        ext = paper.get("externalIds", {})
        doi = ext.get("DOI")
        if not doi and ext.get("ArXiv"):
            doi = f"https://arxiv.org/abs/{ext['ArXiv']}"
        if not doi:
            doi = f"https://www.semanticscholar.org/paper/{paper.get('paperId', '')}"

        pub_date_str = paper.get("publicationDate")
        pub_date = None
        if pub_date_str and dateutil_parser:
            try:
                pub_date = dateutil_parser.parse(pub_date_str).replace(tzinfo=None)
            except Exception:
                pub_date = datetime(year, 1, 1)
        else:
            pub_date = datetime(year, 1, 1)

        out.append({
            "title": title,
            "authors": [a.get("name", "") for a in paper.get("authors", [])[:5]],
            "year": year,
            "venue": paper.get("venue") or "Unknown",
            "doi_or_url": doi,
            "abstract": (paper.get("abstract") or "")[:500],
            "published_date": pub_date,
            "citation_count": paper.get("citationCount", 0),
            "source": "semantic_scholar",
        })

    logger.info(f"Semantic Scholar: fetched {len(out)} papers")
    return out


def fetch_rss(feed_urls: list[str]) -> list[dict]:
    """Fetch entries from RSS feeds."""
    if feedparser is None:
        logger.warning("feedparser not installed — skipping RSS feeds")
        return []
    if not feed_urls:
        logger.info("No RSS feeds configured — skipping RSS")
        return []

    out = []
    for url in feed_urls:
        try:
            feed = feedparser.parse(url)
        except Exception as ex:
            logger.warning(f"RSS parse failed for {url}: {ex}")
            continue

        for item in feed.entries[:10]:
            title = item.get("title", "")
            link = item.get("link", "")
            if not title or not link:
                continue

            pp = item.get("published_parsed")
            if pp:
                pub = datetime(*pp[:6])
            else:
                pub = datetime.now()

            summary = item.get("summary", "")
            # Strip HTML tags from summary
            summary = re.sub(r"<[^>]+>", "", summary)[:300]

            out.append({
                "title": title,
                "authors": ["Editorial"],
                "year": pub.year,
                "venue": "RSS",
                "doi_or_url": link,
                "abstract": summary,
                "published_date": pub,
                "citation_count": 0,
                "source": "rss",
            })

    logger.info(f"RSS: fetched {len(out)} entries from {len(feed_urls)} feeds")
    return out


def format_entry(entry: dict, score: float) -> str:
    """Format a knowledge base entry as markdown."""
    d = datetime.now().strftime("%Y-%m-%d")
    authors = ", ".join(entry.get("authors", [])) or "Unknown"
    title = entry.get("title", "Untitled")
    year = entry.get("year", "")
    venue = entry.get("venue", "Unknown")
    doi = entry.get("doi_or_url", "")
    abstract = entry.get("abstract", "No abstract available.")
    source = entry.get("source", "unknown")

    return (
        f"\n### {d} — {title}\n"
        f"- **Authors:** {authors}\n"
        f"- **Year:** {year}\n"
        f"- **Venue:** {venue}\n"
        f"- **DOI/URL:** {doi}\n"
        f"- **Source:** {source}\n"
        f"- **Relevance Score:** {score}/10\n"
        f"- **Key Finding:** {abstract}\n"
    )


def append_to_brain(entries: list[dict], dry_run: bool = False) -> int:
    """Deduplicate, score, and append new entries to SECOND-KNOWLEDGE-BRAIN.md."""
    if not BRAIN_PATH.exists():
        logger.error(f"Knowledge base not found: {BRAIN_PATH}")
        return 0

    existing = load_existing_hashes()
    now = datetime.now(timezone.utc).replace(tzinfo=None)

    new_entries = []
    for e in entries:
        doi = e.get("doi_or_url", "")
        if not doi:
            continue
        h = compute_hash(doi)
        if h in existing:
            continue
        existing.add(h)
        new_entries.append(e)

    if not new_entries:
        logger.info("No new unique entries found")
        return 0

    # Score and sort
    keywords = load_config().get("knowledge_config", {}).get("keywords", [])
    weights = load_config().get("knowledge_config", {}).get("scoring_weights", {})
    max_new = load_config().get("knowledge_config", {}).get("max_new_entries_per_run", 25)

    for e in new_entries:
        e["_score"] = score_entry(e, keywords, now, weights)

    new_entries.sort(key=lambda x: x["_score"], reverse=True)
    new_entries = new_entries[:max_new]

    text = "".join(format_entry(e, e["_score"]) for e in new_entries)

    if dry_run:
        logger.info(f"[DRY RUN] Would append {len(new_entries)} entries")
        for i, e in enumerate(new_entries):
            logger.info(f"  {i + 1}. [{e['_score']}/10] {e.get('title', 'Untitled')[:80]}")
        return len(new_entries)

    content = BRAIN_PATH.read_text(encoding="utf-8")
    if "## 7. Knowledge Update Log" in content:
        content += text
    else:
        content += "\n## 7. Knowledge Update Log\n" + text

    BRAIN_PATH.write_text(content, encoding="utf-8")
    logger.info(f"Appended {len(new_entries)} new entries to knowledge base")
    return len(new_entries)


def main() -> None:
    """Main entry point for the knowledge update pipeline."""
    ap = argparse.ArgumentParser(
        description="Crawl pipeline for therapeutic-sound-space-design knowledge base"
    )
    ap.add_argument("--dry-run", action="store_true", help="Preview without writing")
    ap.add_argument("--news-only", action="store_true", help="Only fetch RSS feeds")
    ap.add_argument("--keywords", nargs="+", help="Custom keywords for this run")
    ap.add_argument("--config", type=str, default=None, help="Path to config.yaml")
    ap.add_argument("--log-level", type=str, default="INFO", help="Logging level")
    args = ap.parse_args()

    setup_logging(args.log_level)

    config_path = Path(args.config) if args.config else None
    config = load_config(config_path)
    kc = config.get("knowledge_config", {})
    pl = config.get("pipeline", {})

    keywords = args.keywords or kc.get("keywords", [])
    categories = kc.get("arxiv_categories", [])
    arxiv_base = kc.get("arxiv_base", "https://export.arxiv.org/api/query")
    ss_base = kc.get("semantic_scholar_base", "https://api.semanticscholar.org/graph/v1/paper/search")
    rss_feeds = kc.get("rss_feeds", [])
    max_results = kc.get("max_results_per_source", 15)
    rate_limit = pl.get("rate_limit_delay", 1.0)

    logger.info("=" * 60)
    logger.info(f"START: {datetime.now().isoformat()} | dry_run={args.dry_run} | news_only={args.news_only}")
    logger.info(f"Keywords: {keywords[:5]}{'...' if len(keywords) > 5 else ''}")
    logger.info(f"ArXiv categories: {categories}")
    logger.info(f"RSS feeds: {len(rss_feeds)} configured")

    all_entries: list[dict] = []

    if not args.news_only:
        all_entries.extend(fetch_arxiv(keywords, categories, arxiv_base, max_results))
        time.sleep(rate_limit)

        all_entries.extend(fetch_semantic_scholar(keywords, ss_base, max_results))
        time.sleep(rate_limit)

    all_entries.extend(fetch_rss(rss_feeds))

    logger.info(f"Total candidates before dedup: {len(all_entries)}")

    n = append_to_brain(all_entries, args.dry_run)

    logger.info(f"DONE: appended {n} entries")
    logger.info("=" * 60)


if __name__ == "__main__":
    main()
