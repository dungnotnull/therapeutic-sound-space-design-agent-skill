"""
validate_project.py  Skill 224: therapeutic-sound-space-design
8-File Contract + structural integrity validator.
Verifies all mandatory files, frontmatter, sections, quality gates,
knowledge base content, and cross-file consistency.
Exit 0 = all checks pass, non-zero = failures.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"

MANDATORY_FILES = [
    "CLAUDE.md",
    "PROJECT-detail.md",
    "PROJECT-DEVELOPMENT-PHASE-TRACKING.md",
    "README.md",
    "LICENSE",
    "SECOND-KNOWLEDGE-BRAIN.md",
    "requirements.txt",
    ".gitignore",
    "skills/main.md",
    "skills/sub-gather-requirements.md",
    "skills/sub-evidence-collector.md",
    "skills/sub-core-analysis.md",
    "skills/sub-knowledge-updater.md",
    "skills/sub-advisor.md",
    "tools/knowledge_updater.py",
    "tools/test_knowledge_updater.py",
    "tools/run_test_scenarios.py",
    "tools/validate_project.py",
    "tests/test-scenarios.md",
    "tests/TEST_RESULTS.md",
    "pyproject.toml",
    "CHANGELOG.md",
    "CONTRIBUTING.md",
    "config.yaml",
]

checks_passed = 0
checks_failed = 0
failures: list[str] = []


def ok(label: str) -> None:
    global checks_passed
    checks_passed += 1


def fail(label: str, detail: str = "") -> None:
    global checks_failed
    checks_failed += 1
    failures.append(f"{label}: {detail}")


def require(cond: bool, label: str, detail: str = "") -> None:
    if cond:
        ok(label)
    else:
        fail(label, detail)


def read(path: Path) -> str:
    if path.exists():
        return path.read_text(encoding="utf-8")
    return ""


# ---- 1. Mandatory file existence ----
for f in MANDATORY_FILES:
    require((ROOT / f).exists(), f"file present: {f}")


# ---- 2. Sub-skill frontmatter + sections ----
FM_RE = re.compile(r"^---\s*\n(.*?\n)---", re.S)
for sf in sorted(SKILLS.glob("sub-*.md")):
    txt = read(sf)
    m = FM_RE.search(txt)
    require(bool(m), f"{sf.name}: frontmatter")
    if m:
        require(
            "name:" in m.group(1) and "description:" in m.group(1),
            f"{sf.name}: name+description in frontmatter",
        )
    for section in ["Role & Persona", "Workflow", "Output Format", "Quality Gates"]:
        require(section in txt, f"{sf.name}: section '{section}'")


# ---- 3. main.md structure ----
main_txt = read(ROOT / "skills/main.md")
require(not not FM_RE.search(main_txt), "main.md: frontmatter")
for section in [
    "Role & Persona",
    "Harness Execution Protocol",
    "Quality Gates",
    "Graceful Degradation",
    "Sub-skills Available",
    "Output Format",
]:
    require(section in main_txt, f"main.md: section '{section}'")
require("Pre-Flight" in main_txt, "main.md: pre-flight language detection")
require("LIMITATION" in main_txt, "main.md: LIMITATION banner")
require("limitation" in main_txt.lower(), "main.md: limitation/error handling")


# ---- 4. Quality gates in main.md ----
GATE_IDS = ["U1", "U2", "U3", "U4", "U5", "U6", "G1", "G2", "G3", "G4"]
for gid in GATE_IDS:
    require(gid in main_txt, f"main.md: quality gate {gid}")

VERDICTS = [
    "Evidence-Based Design",
    "Conditional (tune acoustics)",
    "Limited Evidence (traditional)",
    "Inconclusive",
]
adv_txt = read(ROOT / "skills/sub-advisor.md")
for v in VERDICTS:
    require(v in adv_txt or v in main_txt, f"verdict category: {v}")


# ---- 5. Knowledge base validation ----
brain = read(ROOT / "SECOND-KNOWLEDGE-BRAIN.md")
require("Tier 1" in brain and "Tier 4" in brain, "brain: tier hierarchy 1-4")
require("## 1. Core Concepts" in brain or "## 1." in brain, "brain: core concepts section")
require("## 2. Key Research" in brain or "## 2." in brain, "brain: key research section")
require("## 4. Authoritative Data Sources" in brain, "brain: data sources section")
require("## 6. Self-Update Protocol" in brain, "brain: self-update protocol")
dois = re.findall(r"10\.\d{4,9}/[^\s|\[\]]+", brain)
require(len(dois) >= 4, f"brain: >=4 DOI-cited refs (found {len(dois)})")


# ---- 6. knowledge_updater.py ----
ku = read(ROOT / "tools/knowledge_updater.py")
require("KNOWLEDGE_CONFIG" in ku or "knowledge_config" in ku, "knowledge_updater: KNOWLEDGE_CONFIG present")
require("compute_hash" in ku, "knowledge_updater: SHA256 hash function")
require("score_entry" in ku, "knowledge_updater: scoring function")
require("--dry-run" in ku, "knowledge_updater: --dry-run flag")
require("--news-only" in ku, "knowledge_updater: --news-only flag")
require("--keywords" in ku, "knowledge_updater: --keywords flag")


# ---- 7. Config file ----
# Check new modular config location first, then fallback to root
cfg_path = ROOT / "config" / "knowledge.yaml"
if not cfg_path.exists():
    cfg_path = ROOT / "config.yaml"

cfg = read(cfg_path)
require("knowledge_config:" in cfg or "keywords:" in cfg, "config.yaml: knowledge_config section")
require("arxiv_categories:" in cfg, "config.yaml: arxiv_categories")
require("rss_feeds:" in cfg, "config.yaml: rss_feeds")


# ---- 8. pyproject.toml ----
ppt = read(ROOT / "pyproject.toml")
require("[project]" in ppt, "pyproject.toml: [project] section")
require("therapeutic-sound-space-design" in ppt.lower(), "pyproject.toml: project name")


# ---- 9. Test scenarios ----
sc = read(ROOT / "tests/test-scenarios.md")
require("Scenario" in sc, "test-scenarios: has scenarios")
scenario_count = sc.count("Scenario")
require(scenario_count >= 6, f"test-scenarios: >=6 scenarios (found {scenario_count})")
require("degraded" in sc.lower(), "test-scenarios: degraded-mode scenario")
require("conflict" in sc.lower() or "comparison" in sc.lower() or "compare" in sc.lower(),
        "test-scenarios: comparison/conflict scenario")


# ---- 10. Open-source docs ----
contrib = read(ROOT / "CONTRIBUTING.md")
require("Contributing" in contrib, "CONTRIBUTING.md: heading present")
changelog = read(ROOT / "CHANGELOG.md")
require("Changelog" in changelog or "Change Log" in changelog, "CHANGELOG.md: heading present")


# ---- 11. README ----
readme = read(ROOT / "README.md")
require("Installation" in readme or "Install" in readme, "README: installation section")
require("Usage" in readme, "README: usage section")
require("## License" in readme or "MIT" in readme, "README: license info")


# ---- 12. CLAUDE.md ----
claude = read(ROOT / "CLAUDE.md")
require("Current Phase" in claude, "CLAUDE.md: phase info")
require("v1.0.0" in claude or "Production" in claude, "CLAUDE.md: version/production status")


# ---- 13. PDPT ----
pdpt = read(ROOT / "PROJECT-DEVELOPMENT-PHASE-TRACKING.md")
require("100%" in pdpt, "PDPT: 100% complete markers")
for ph in range(6):
    require(f"Phase {ph}" in pdpt, f"PDPT: Phase {ph} mentioned")


# ---- Report ----
total = checks_passed + checks_failed
print(f"\n[validate_project] {checks_passed}/{total} checks passed")
if failures:
    for f_msg in failures:
        print(f"  FAIL  {f_msg}")
    sys.exit(1)
print("[OK] All checks passed  8-File Contract + structural integrity verified")
sys.exit(0)
