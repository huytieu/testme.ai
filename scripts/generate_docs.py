#!/usr/bin/env python3
"""
Documentation and export generation script for the Test Sites Catalog.

Generates:
- docs/README.generated.md - Main documentation with site listings
- docs/categories.generated.md - Taxonomy documentation
- data/exports/sites.json - JSON export
- data/exports/sites.csv - CSV export
- data/exports/sites.ndjson - Newline-delimited JSON export
"""

import csv
import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Dict

import yaml

# Project paths
ROOT_DIR = Path(__file__).parent.parent
DATA_DIR = ROOT_DIR / "data"
DOCS_DIR = ROOT_DIR / "docs"
EXPORTS_DIR = DATA_DIR / "exports"

SITES_FILE = DATA_DIR / "sites.yaml"
CATEGORIES_FILE = DATA_DIR / "categories.yaml"

# Ensure directories exist
DOCS_DIR.mkdir(exist_ok=True)
EXPORTS_DIR.mkdir(exist_ok=True)


def load_yaml(path: Path) -> dict:
    """Load a YAML file."""
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def get_status_emoji(status: str) -> str:
    """Get emoji indicator for status."""
    return {
        "active": "🟢",
        "flaky": "🟡",
        "down": "🔴",
        "blocked": "🚫",
    }.get(status, "❓")


def get_feature_display(features: dict, key_features: List[str]) -> str:
    """Get display string for key features."""
    active = [f for f in key_features if features.get(f)]
    return ", ".join(active) if active else "-"


def generate_readme(sites: List[dict], taxonomy: dict) -> str:
    """Generate the main README.generated.md content."""
    # Build category lookup
    cat_lookup = {cat["id"]: cat["name"] for cat in taxonomy.get("categories", [])}

    # Group sites by category
    by_category = defaultdict(list)
    for site in sites:
        by_category[site.get("category", "uncategorized")].append(site)

    # Count statistics
    total_sites = len(sites)
    active_count = sum(1 for s in sites if s.get("status") == "active")
    categories_used = len(by_category)

    # Status breakdown
    status_counts = defaultdict(int)
    for site in sites:
        status_counts[site.get("status", "unknown")] += 1

    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    lines = [
        "# Test Sites Catalog",
        "",
        "> A curated collection of real websites for software testing, organized by category and tagged for easy discovery.",
        "",
        "<!-- This file is auto-generated. Do not edit directly. -->",
        f"<!-- Last updated: {now} -->",
        "",
        "## Overview",
        "",
        f"This catalog contains **{total_sites} sites** across **{categories_used} categories**.",
        "",
        "### Status Summary",
        "",
        "| Status | Count |",
        "|--------|-------|",
    ]

    for status in ["active", "flaky", "down", "blocked"]:
        emoji = get_status_emoji(status)
        count = status_counts.get(status, 0)
        lines.append(f"| {emoji} {status.capitalize()} | {count} |")

    lines.extend([
        "",
        "### Categories",
        "",
        "| Category | Sites |",
        "|----------|-------|",
    ])

    # Sort categories by count descending
    sorted_cats = sorted(by_category.items(), key=lambda x: (-len(x[1]), x[0]))
    for cat_id, cat_sites in sorted_cats:
        cat_name = cat_lookup.get(cat_id, cat_id)
        anchor = cat_id.lower().replace(" ", "-")
        lines.append(f"| [{cat_name}](#{anchor}) | {len(cat_sites)} |")

    lines.extend([
        "",
        "---",
        "",
        "## Sites by Category",
        "",
    ])

    # Key features to display
    key_features = ["requires_login", "has_api", "allows_automation", "has_captcha"]

    # Generate per-category tables
    for cat_id, cat_sites in sorted_cats:
        cat_name = cat_lookup.get(cat_id, cat_id)
        lines.extend([
            f"### {cat_name}",
            "",
            "| Status | Name | URL | Tags | Features |",
            "|--------|------|-----|------|----------|",
        ])

        # Sort sites by name
        for site in sorted(cat_sites, key=lambda s: s.get("name", "").lower()):
            status = get_status_emoji(site.get("status", "unknown"))
            name = site.get("name", "Unknown")
            url = site.get("url", "")
            tags = ", ".join(site.get("tags", [])[:3])  # Show first 3 tags
            if len(site.get("tags", [])) > 3:
                tags += "..."
            features = site.get("features", {})
            feature_str = get_feature_display(features, key_features)

            lines.append(f"| {status} | **{name}** | [{url}]({url}) | {tags} | {feature_str} |")

        lines.append("")

    lines.extend([
        "---",
        "",
        "## Legend",
        "",
        "### Status Indicators",
        "",
        "- 🟢 **Active** - Site is up and responding normally",
        "- 🟡 **Flaky** - Site has intermittent availability issues",
        "- 🔴 **Down** - Site is currently unreachable",
        "- 🚫 **Blocked** - Site blocks automated access (403/429)",
        "",
        "### Feature Columns",
        "",
        "- **requires_login** - Core functionality needs authentication",
        "- **has_api** - Provides API access",
        "- **allows_automation** - Explicitly permits automation",
        "- **has_captcha** - Uses CAPTCHA or bot detection",
        "",
        "---",
        "",
        "*See [categories.generated.md](categories.generated.md) for the full taxonomy.*",
        "",
        "*See [CONTRIBUTING.md](CONTRIBUTING.md) for how to add sites.*",
    ])

    return "\n".join(lines)


def generate_categories_doc(taxonomy: dict) -> str:
    """Generate the categories.generated.md content."""
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    lines = [
        "# Test Sites Catalog - Taxonomy",
        "",
        "> Complete reference for categories, tags, and feature flags.",
        "",
        "<!-- This file is auto-generated. Do not edit directly. -->",
        f"<!-- Last updated: {now} -->",
        "",
        "## Categories",
        "",
        "Each site must have exactly one primary category.",
        "",
        "| ID | Name | Description |",
        "|----|------|-------------|",
    ]

    for cat in taxonomy.get("categories", []):
        lines.append(f"| `{cat['id']}` | {cat['name']} | {cat.get('description', '')} |")

    lines.extend([
        "",
        "## Tags",
        "",
        "Sites can have multiple tags for classification.",
        "",
        "| ID | Description |",
        "|----|-------------|",
    ])

    for tag in taxonomy.get("tags", []):
        lines.append(f"| `{tag['id']}` | {tag.get('description', '')} |")

    lines.extend([
        "",
        "## Feature Flags",
        "",
        "Boolean attributes that describe site capabilities.",
        "",
        "| ID | Description |",
        "|----|-------------|",
    ])

    for feat in taxonomy.get("features", []):
        lines.append(f"| `{feat['id']}` | {feat.get('description', '')} |")

    lines.extend([
        "",
        "---",
        "",
        "## Usage Guidelines",
        "",
        "### Choosing a Category",
        "",
        "- Pick the **primary purpose** of the site",
        "- If a site spans multiple domains (e.g., e-commerce + social), choose the dominant one",
        "- Use `test-sandbox` only for sites explicitly designed for testing",
        "",
        "### Choosing Tags",
        "",
        "- Add tags that describe **technical characteristics** (forms, pagination, SPA)",
        "- Add tags that describe **content types** (images, video, data-tables)",
        "- Use `practice-target` for sites intended for testing practice",
        "- Use `needs_review` for newly discovered sites pending verification",
        "",
        "### Setting Features",
        "",
        "- Only set features to `true` when the feature is clearly present",
        "- `requires_login` = core functionality is gated behind auth",
        "- `allows_automation` = site has explicit policy allowing automation",
        "- `has_captcha` = site uses CAPTCHA on key flows",
    ])

    return "\n".join(lines)


def generate_json_export(sites: List[dict]) -> str:
    """Generate JSON export."""
    export_data = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "count": len(sites),
        "sites": sites
    }
    return json.dumps(export_data, indent=2, ensure_ascii=False)


def generate_csv_export(sites: List[dict]) -> str:
    """Generate CSV export."""
    import io

    output = io.StringIO()
    fieldnames = [
        "id", "name", "url", "category", "tags", "status",
        "notes", "added_by", "last_checked",
        "requires_login", "has_api", "allows_automation", "has_captcha"
    ]

    writer = csv.DictWriter(output, fieldnames=fieldnames, extrasaction="ignore")
    writer.writeheader()

    for site in sites:
        row = {
            "id": site.get("id", ""),
            "name": site.get("name", ""),
            "url": site.get("url", ""),
            "category": site.get("category", ""),
            "tags": "|".join(site.get("tags", [])),
            "status": site.get("status", ""),
            "notes": site.get("notes", ""),
            "added_by": site.get("added_by", ""),
            "last_checked": site.get("last_checked", ""),
            "requires_login": site.get("features", {}).get("requires_login", False),
            "has_api": site.get("features", {}).get("has_api", False),
            "allows_automation": site.get("features", {}).get("allows_automation", False),
            "has_captcha": site.get("features", {}).get("has_captcha", False),
        }
        writer.writerow(row)

    return output.getvalue()


def generate_ndjson_export(sites: List[dict]) -> str:
    """Generate newline-delimited JSON export."""
    lines = []
    for site in sites:
        lines.append(json.dumps(site, ensure_ascii=False))
    return "\n".join(lines)


def main():
    print("Loading data...")
    sites_data = load_yaml(SITES_FILE)
    sites = sites_data.get("sites", [])
    taxonomy = load_yaml(CATEGORIES_FILE)

    print(f"Found {len(sites)} sites")

    # Generate documentation
    print("Generating docs/README.generated.md...")
    readme_content = generate_readme(sites, taxonomy)
    (DOCS_DIR / "README.generated.md").write_text(readme_content, encoding="utf-8")

    print("Generating docs/categories.generated.md...")
    categories_content = generate_categories_doc(taxonomy)
    (DOCS_DIR / "categories.generated.md").write_text(categories_content, encoding="utf-8")

    # Generate exports
    print("Generating data/exports/sites.json...")
    json_content = generate_json_export(sites)
    (EXPORTS_DIR / "sites.json").write_text(json_content, encoding="utf-8")

    print("Generating data/exports/sites.csv...")
    csv_content = generate_csv_export(sites)
    (EXPORTS_DIR / "sites.csv").write_text(csv_content, encoding="utf-8")

    print("Generating data/exports/sites.ndjson...")
    ndjson_content = generate_ndjson_export(sites)
    (EXPORTS_DIR / "sites.ndjson").write_text(ndjson_content, encoding="utf-8")

    print("Done!")
    print(f"  - Docs: {DOCS_DIR}")
    print(f"  - Exports: {EXPORTS_DIR}")


if __name__ == "__main__":
    main()
