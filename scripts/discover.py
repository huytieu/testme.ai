#!/usr/bin/env python3
"""
Site discovery script for the Test Sites Catalog.

Discovers new candidate sites from curated source pages and creates
a PR for human review. This script is designed to be safe and ethical:
- Only fetches from pre-approved source pages
- Uses polite request patterns (delays, user-agent)
- Never auto-merges; always requires human review
- Filters out obviously inappropriate URLs
"""

import argparse
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import NamedTuple, List, Set, Optional
from urllib.parse import urljoin, urlparse

import requests
import yaml
from bs4 import BeautifulSoup

# Project paths
ROOT_DIR = Path(__file__).parent.parent
DATA_DIR = ROOT_DIR / "data"
SITES_FILE = DATA_DIR / "sites.yaml"

# User agent
USER_AGENT = "TestSitesCatalog/1.0 (https://github.com/test-sites-catalog; discovery-bot)"

# Request settings
REQUEST_TIMEOUT = 10
REQUEST_DELAY = 2.0  # Delay between requests in seconds

# Curated source pages for discovering test sites
# These are carefully selected pages that list public websites suitable for testing
SOURCE_PAGES = [
    {
        "url": "https://github.com/public-apis/public-apis",
        "name": "Public APIs GitHub",
        "category_hint": "apis-data",
    },
    {
        "url": "https://www.guru99.com/live-testing-project.html",
        "name": "Guru99 Test Sites",
        "category_hint": "test-sandbox",
    },
    {
        "url": "https://automationpanda.com/2021/12/29/want-to-practice-test-automation-try-these-demo-sites/",
        "name": "Automation Panda Demo Sites",
        "category_hint": "test-sandbox",
    },
]

# URL patterns to filter out (case-insensitive regex)
BLOCKED_PATTERNS = [
    r"facebook\.com",
    r"twitter\.com",
    r"instagram\.com",
    r"tiktok\.com",
    r"youtube\.com",
    r"google\.com/(search|maps|mail)",
    r"linkedin\.com",
    r"apple\.com",
    r"microsoft\.com",
    r"play\.google\.com",
    r"apps\.apple\.com",
    r"mailto:",
    r"tel:",
    r"javascript:",
    r"\.pdf$",
    r"\.zip$",
    r"\.exe$",
    r"\.dmg$",
    r"\.(jpg|jpeg|png|gif|svg|webp)$",
    r"#",  # Fragment-only links
    r"share|tweet|follow|login|signup|register",  # Social/auth links
    r"privacy|terms|cookie|policy",  # Legal pages
    r"localhost",
    r"127\.0\.0\.1",
    r"0\.0\.0\.0",
]


class DiscoveredSite(NamedTuple):
    """A discovered site candidate."""
    url: str
    domain: str
    source_page: str
    category_hint: str


def load_yaml(path: Path) -> dict:
    """Load a YAML file."""
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def save_yaml(path: Path, data: dict) -> None:
    """Save data to a YAML file."""
    with open(path, "w", encoding="utf-8") as f:
        yaml.dump(data, f, default_flow_style=False, allow_unicode=True, sort_keys=False)


def get_canonical_domain(url: str) -> str:
    """Extract canonical domain from URL."""
    parsed = urlparse(url)
    domain = parsed.netloc.lower()
    if domain.startswith("www."):
        domain = domain[4:]
    return domain


def normalize_url(url: str) -> str:
    """Normalize URL to canonical form."""
    parsed = urlparse(url)
    scheme = parsed.scheme.lower() or "https"
    netloc = parsed.netloc.lower()

    # Ensure https where possible
    if scheme == "http":
        scheme = "https"

    # Clean path
    path = parsed.path
    if path != "/" and path.endswith("/"):
        path = path.rstrip("/")
    if not path:
        path = "/"

    return f"{scheme}://{netloc}{path}"


def is_valid_url(url: str) -> bool:
    """Check if URL is valid and not blocked."""
    if not url:
        return False

    parsed = urlparse(url)

    # Must have valid scheme and host
    if parsed.scheme not in ("http", "https"):
        return False
    if not parsed.netloc:
        return False

    # Check against blocked patterns
    for pattern in BLOCKED_PATTERNS:
        if re.search(pattern, url, re.IGNORECASE):
            return False

    return True


def extract_links(html: str, base_url: str) -> List[str]:
    """Extract valid links from HTML content."""
    soup = BeautifulSoup(html, "html.parser")
    links = []

    for anchor in soup.find_all("a", href=True):
        href = anchor.get("href", "").strip()
        if not href:
            continue

        # Resolve relative URLs
        full_url = urljoin(base_url, href)

        # Validate and normalize
        if is_valid_url(full_url):
            normalized = normalize_url(full_url)
            links.append(normalized)

    return list(set(links))  # Deduplicate


def fetch_page(url: str) -> Optional[str]:
    """Fetch a page with polite request settings."""
    headers = {"User-Agent": USER_AGENT}

    try:
        response = requests.get(
            url,
            headers=headers,
            timeout=REQUEST_TIMEOUT,
            allow_redirects=True
        )
        response.raise_for_status()
        return response.text
    except Exception as e:
        print(f"  Error fetching {url}: {e}")
        return None


def get_existing_domains(sites: List[dict]) -> Set[str]:
    """Get set of domains already in the catalog."""
    domains = set()
    for site in sites:
        url = site.get("url", "")
        if url:
            domains.add(get_canonical_domain(url))
    return domains


def discover_sites(dry_run: bool = False) -> List[DiscoveredSite]:
    """
    Discover new sites from source pages.

    Returns list of discovered sites not already in catalog.
    """
    # Load existing sites
    sites_data = load_yaml(SITES_FILE)
    existing_sites = sites_data.get("sites", [])
    existing_domains = get_existing_domains(existing_sites)

    print(f"Loaded {len(existing_domains)} existing domains")

    discovered = []

    for source in SOURCE_PAGES:
        print(f"\nProcessing: {source['name']}")
        print(f"  URL: {source['url']}")

        html = fetch_page(source["url"])
        if not html:
            continue

        links = extract_links(html, source["url"])
        print(f"  Found {len(links)} valid links")

        for link in links:
            domain = get_canonical_domain(link)

            # Skip if already in catalog
            if domain in existing_domains:
                continue

            # Skip if already discovered in this run
            if any(d.domain == domain for d in discovered):
                continue

            discovered.append(DiscoveredSite(
                url=link,
                domain=domain,
                source_page=source["name"],
                category_hint=source.get("category_hint", "utilities"),
            ))

        # Be polite
        time.sleep(REQUEST_DELAY)

    print(f"\nDiscovered {len(discovered)} new candidates")
    return discovered


def generate_site_id(url: str) -> str:
    """Generate a site ID from URL."""
    domain = get_canonical_domain(url)
    # Clean domain to create slug
    slug = re.sub(r"[^a-z0-9]+", "-", domain.lower()).strip("-")
    return slug[:64]


def generate_site_name(url: str) -> str:
    """Generate a readable name from URL."""
    domain = get_canonical_domain(url)
    # Capitalize parts
    parts = domain.replace("-", " ").replace(".", " ").split()
    return " ".join(p.capitalize() for p in parts if p not in ("com", "org", "net", "io"))


def create_site_entry(discovered: DiscoveredSite) -> dict:
    """Create a site entry for the catalog."""
    return {
        "id": generate_site_id(discovered.url),
        "name": generate_site_name(discovered.url),
        "url": discovered.url,
        "category": discovered.category_hint,
        "tags": ["needs_review"],
        "features": {},
        "notes": f"Discovered from {discovered.source_page} - needs review",
        "added_by": "discovery-bot",
        "status": "active",
    }


def create_pr_branch(discovered: List[DiscoveredSite]) -> Optional[str]:
    """
    Create a branch with new sites and open a PR.

    Returns the PR URL if successful.
    """
    if not discovered:
        print("No new sites to add")
        return None

    # Check if we're in a git repo
    try:
        subprocess.run(["git", "status"], check=True, capture_output=True, cwd=ROOT_DIR)
    except subprocess.CalledProcessError:
        print("Error: Not in a git repository")
        return None

    # Create branch name
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    branch_name = f"discovery/candidates-{timestamp}"

    # Load current sites
    sites_data = load_yaml(SITES_FILE)
    sites = sites_data.get("sites", [])

    # Add new entries
    for disc in discovered:
        entry = create_site_entry(disc)
        sites.append(entry)

    sites_data["sites"] = sites

    # Create and checkout branch
    print(f"Creating branch: {branch_name}")
    subprocess.run(["git", "checkout", "-b", branch_name], check=True, cwd=ROOT_DIR)

    # Save updated sites
    save_yaml(SITES_FILE, sites_data)

    # Commit changes
    subprocess.run(["git", "add", str(SITES_FILE)], check=True, cwd=ROOT_DIR)

    commit_msg = f"chore: add {len(discovered)} discovered site candidates"
    subprocess.run(["git", "commit", "-m", commit_msg], check=True, cwd=ROOT_DIR)

    # Push branch
    print("Pushing branch...")
    subprocess.run(["git", "push", "-u", "origin", branch_name], check=True, cwd=ROOT_DIR)

    # Create PR using gh CLI
    print("Creating pull request...")

    pr_body = "## Discovered Sites\n\n"
    pr_body += "The following sites were discovered from curated source pages:\n\n"

    for disc in discovered:
        pr_body += f"- **{disc.domain}** (from {disc.source_page})\n"
        pr_body += f"  - URL: {disc.url}\n"
        pr_body += f"  - Category hint: {disc.category_hint}\n\n"

    pr_body += "## Review Required\n\n"
    pr_body += "- [ ] Verify each site is appropriate for the catalog\n"
    pr_body += "- [ ] Update category assignments as needed\n"
    pr_body += "- [ ] Add relevant tags\n"
    pr_body += "- [ ] Update feature flags\n"
    pr_body += "- [ ] Remove the `needs_review` tag after verification\n"

    try:
        result = subprocess.run(
            [
                "gh", "pr", "create",
                "--title", f"chore: discovered new candidate sites (review required)",
                "--body", pr_body,
                "--label", "needs-review",
            ],
            check=True,
            capture_output=True,
            text=True,
            cwd=ROOT_DIR
        )
        pr_url = result.stdout.strip()
        print(f"Created PR: {pr_url}")
        return pr_url
    except subprocess.CalledProcessError as e:
        print(f"Error creating PR: {e.stderr}")
        return None
    except FileNotFoundError:
        print("Error: GitHub CLI (gh) not found. Install from https://cli.github.com/")
        return None


def main():
    parser = argparse.ArgumentParser(description="Discover new sites for the catalog")
    parser.add_argument("--dry-run", action="store_true", help="Only show discoveries, don't create PR")
    parser.add_argument("--max-sites", type=int, default=10, help="Maximum sites to add per run")

    args = parser.parse_args()

    print("Test Sites Catalog - Discovery Bot")
    print("=" * 40)
    print()

    # Discover sites
    discovered = discover_sites(dry_run=args.dry_run)

    if not discovered:
        print("No new sites discovered")
        return

    # Limit to max sites
    if len(discovered) > args.max_sites:
        print(f"Limiting to {args.max_sites} sites")
        discovered = discovered[:args.max_sites]

    # Show discoveries
    print("\nDiscovered candidates:")
    for disc in discovered:
        print(f"  - {disc.domain} (from {disc.source_page})")

    if args.dry_run:
        print("\nDry run - no changes made")
        return

    # Create PR
    print("\nCreating PR...")
    pr_url = create_pr_branch(discovered)

    if pr_url:
        print(f"\nSuccess! PR created: {pr_url}")
    else:
        print("\nFailed to create PR")
        sys.exit(1)


if __name__ == "__main__":
    main()
