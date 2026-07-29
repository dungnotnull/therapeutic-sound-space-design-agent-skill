"""
test_knowledge_updater.py — Skill 224: therapeutic-sound-space-design
Comprehensive unit tests for the knowledge updater pipeline:
hash dedup, scoring, formatting, dedup against existing entries, edge cases.
"""
import datetime
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import knowledge_updater as ku

PASSED = 0
FAILED = 0


def ok(label: str) -> None:
    global PASSED
    PASSED += 1
    print(f"  [PASS] {label}")


def fail(label: str, reason: str = "") -> None:
    global FAILED
    FAILED += 1
    print(f"  [FAIL] {label}: {reason}")


def assert_true(cond: bool, label: str) -> None:
    if cond:
        ok(label)
    else:
        fail(label, "expected True, got False")


def assert_equal(a, b, label: str) -> None:
    if a == b:
        ok(label)
    else:
        fail(label, f"expected {b!r}, got {a!r}")


def assert_in_range(val, lo, hi, label: str) -> None:
    if lo <= val <= hi:
        ok(label)
    else:
        fail(label, f"{val} not in [{lo}, {hi}]")


# ---- 1. SHA256 Hash Dedup Tests ----
print("\n=== Hash Dedup Tests ===")

assert_equal(
    ku.compute_hash("https://doi.org/10.1002/test"),
    ku.compute_hash("https://doi.org/10.1002/test"),
    "same URL produces same hash",
)

assert_true(
    ku.compute_hash("HTTP://DOI.ORG/10.1002/TEST") == ku.compute_hash("https://doi.org/10.1002/test"),
    "hash is case-insensitive",
)

assert_true(
    ku.compute_hash("  https://doi.org/10.1002/test  ") == ku.compute_hash("https://doi.org/10.1002/test"),
    "hash is whitespace-insensitive (strip applied)",
)

assert_true(
    ku.compute_hash("https://a.com/1") != ku.compute_hash("https://a.com/2"),
    "different URLs produce different hashes",
)

# Empty string edge case
h_empty = ku.compute_hash("")
assert_true(len(h_empty) == 64, "empty string produces valid hash")


# ---- 2. Composite Scoring Tests ----
print("\n=== Scoring Tests ===")

now = datetime.datetime.now()
keywords = ku.load_config().get("knowledge_config", {}).get("keywords", [
    "music therapy", "binaural beats", "psychoacoustics"
])
default_weights = {"recency": 0.4, "keyword_relevance": 0.4, "citation_count": 0.2}

# Perfect match entry
e_perfect = {
    "title": " ".join(keywords),
    "abstract": " ".join(keywords),
    "published_date": now,
    "citation_count": 1000,
}
s = ku.score_entry(e_perfect, keywords, now, default_weights)
assert_in_range(s, 0, 10, f"perfect match score in range: {s}")
assert_true(s > 8.0, f"perfect match score high: {s}")

# Minimal entry
e_minimal = {
    "title": "Unrelated Title",
    "abstract": "Nothing to do with music or sound",
    "published_date": now - datetime.timedelta(days=2000),
    "citation_count": 0,
}
s2 = ku.score_entry(e_minimal, keywords, now, default_weights)
assert_in_range(s2, 0, 10, f"minimal match score in range: {s2}")
assert_true(s2 < 3.0, f"minimal match score low: {s2}")

# Recently published, no keywords
e_recent = {
    "title": "ZXCVB NMQWE",
    "abstract": "asdfgh jklqpw",
    "published_date": now,
    "citation_count": 0,
}
s3 = ku.score_entry(e_recent, keywords, now, default_weights)
assert_true(s3 <= 4.5, f"recent no-keyword entry score reasonable: {s3}")

# High citations, old, no keywords
e_cited = {
    "title": "Old Paper",
    "abstract": "irrelevant content",
    "published_date": now - datetime.timedelta(days=3000),
    "citation_count": 5000,
}
s4 = ku.score_entry(e_cited, keywords, now, default_weights)
assert_in_range(s4, 0, 10, f"cited old entry score in range: {s4}")

# No published_date (should not crash)
e_no_date = {
    "title": " ".join(keywords[:3]),
    "abstract": "",
    "published_date": None,
    "citation_count": 0,
}
s5 = ku.score_entry(e_no_date, keywords, now, default_weights)
assert_in_range(s5, 0, 10, f"no-date entry score in range: {s5}")

# Custom weights
custom_weights = {"recency": 0.0, "keyword_relevance": 1.0, "citation_count": 0.0}
s6 = ku.score_entry(e_perfect, keywords, now, custom_weights)
assert_in_range(s6, 9, 10, f"custom weight score near max: {s6}")


# ---- 3. Entry Formatting Tests ----
print("\n=== Formatting Tests ===")

entry = {
    "title": "Test Paper Title",
    "authors": ["Author One", "Author Two"],
    "year": 2026,
    "venue": "Test Journal",
    "doi_or_url": "https://doi.org/10.1000/test",
    "abstract": "This is a test abstract for validation.",
    "source": "test",
}
formatted = ku.format_entry(entry, 7.5)

assert_true("Test Paper Title" in formatted, "formatted entry has title")
assert_true("Author One" in formatted, "formatted entry has authors")
assert_true("2026" in formatted, "formatted entry has year")
assert_true("Test Journal" in formatted, "formatted entry has venue")
assert_true("DOI/URL:" in formatted, "formatted entry has DOI label")
assert_true("https://doi.org/10.1000/test" in formatted, "formatted entry has DOI URL")
assert_true("Relevance Score:" in formatted, "formatted entry has score label")
assert_true("7.5/10" in formatted, "formatted entry has score value")
assert_true("Key Finding:" in formatted, "formatted entry has key finding label")
assert_true("test abstract" in formatted, "formatted entry has abstract")
assert_true("Source:" in formatted, "formatted entry has source label")

# Missing authors
e_min = {"title": "T", "authors": [], "year": 2026, "venue": "V", "doi_or_url": "https://x", "abstract": "ab", "source": "test"}
f_min = ku.format_entry(e_min, 5.0)
assert_true("Unknown" in f_min, "missing authors → 'Unknown'")


# ---- 4. Knowledge Config Tests ----
print("\n=== Config Tests ===")

config = ku.load_config()
kc = config.get("knowledge_config", {})
assert_true("keywords" in kc, "config has keywords")
assert_true(len(kc.get("keywords", [])) >= 5, f"config has >=5 keywords: {len(kc.get('keywords', []))}")
assert_true("arxiv_categories" in kc, "config has arxiv_categories")
assert_true("scoring_weights" in kc, "config has scoring_weights")
assert_in_range(sum(kc.get("scoring_weights", {}).values()), 0.99, 1.01,
                "scoring weights sum to ~1.0")


# ---- 5. Existing Hash Loading (reads from SECOND-KNOWLEDGE-BRAIN.md) ----
print("\n=== Existing Hash Loading Tests ===")

existing = ku.load_existing_hashes()
assert_true(isinstance(existing, set), "load_existing_hashes returns a set")
assert_true(len(existing) >= 4, f"brain has >=4 entries registered: {len(existing)}")


# ---- Report ----
total = PASSED + FAILED
print(f"\n{'='*50}")
print(f"Results: {PASSED}/{total} passed")
if FAILED:
    print(f"FAILURES: {FAILED}")
    sys.exit(1)
print("All knowledge_updater tests passed!")
