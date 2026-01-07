#!/usr/bin/env python3
"""
Validation script for the Test Sites Catalog.

Validates sites.yaml against:
- JSON Schema (data/schema.json)
- Taxonomy constraints (data/categories.yaml)
- Duplicate domain detection
- URL normalization and validation
- Optional reachability checks
"""

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, List, Set, Tuple, Optional, Dict
from urllib.parse import urlparse, urlunparse, parse_qs, urlencode

import jsonschema
import requests
import yaml

# Project paths
ROOT_DIR = Path(__file__).parent.parent
DATA_DIR = ROOT_DIR / "data"
SITES_FILE = DATA_DIR / "sites.yaml"
CATEGORIES_FILE = DATA_DIR / "categories.yaml"
SCHEMA_FILE = DATA_DIR / "schema.json"

# User agent for reachability checks
USER_AGENT = "TestSitesCatalog/1.0 (https://github.com/test-sites-catalog; validation-check)"

# Tracking params to strip from URLs
TRACKING_PARAMS = {
    "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content",
    "fbclid", "gclid", "msclkid", "ref", "source", "campaign",
}


class ValidationError(Exception):
    """Custom exception for validation errors."""
    pass


def load_yaml(path: Path) -> dict:
    """Load a YAML file."""
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_json(path: Path) -> dict:
    """Load a JSON file."""
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_yaml(path: Path, data: dict) -> None:
    """Save data to a YAML file."""
    with open(path, "w", encoding="utf-8") as f:
        yaml.dump(data, f, default_flow_style=False, allow_unicode=True, sort_keys=False)


def normalize_url(url: str) -> str:
    """
    Normalize a URL:
    - Strip tracking parameters
    - Force https where possible (preserve http if explicitly needed)
    - Remove trailing slash except for root path
    - Lowercase scheme and host
    """
    parsed = urlparse(url)

    # Lowercase scheme and host
    scheme = parsed.scheme.lower()
    netloc = parsed.netloc.lower()

    # Strip tracking params
    if parsed.query:
        params = parse_qs(parsed.query, keep_blank_values=True)
        filtered_params = {
            k: v for k, v in params.items()
            if k.lower() not in TRACKING_PARAMS
        }
        query = urlencode(filtered_params, doseq=True) if filtered_params else ""
    else:
        query = ""

    # Normalize path - remove trailing slash unless it's root
    path = parsed.path
    if path != "/" and path.endswith("/"):
        path = path.rstrip("/")
    if not path:
        path = "/"

    # Reconstruct URL
    normalized = urlunparse((scheme, netloc, path, "", query, ""))
    return normalized


def get_canonical_domain(url: str) -> str:
    """Extract canonical domain from URL for deduplication."""
    parsed = urlparse(url)
    domain = parsed.netloc.lower()
    # Remove www. prefix for canonical comparison
    if domain.startswith("www."):
        domain = domain[4:]
    return domain


def generate_id(name: str, url: str) -> str:
    """Generate a deterministic ID from name and domain."""
    domain = get_canonical_domain(url)
    # Create slug from name
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    # If slug is too short or generic, include domain hash
    if len(slug) < 3:
        domain_hash = hashlib.md5(domain.encode()).hexdigest()[:6]
        slug = f"{slug}-{domain_hash}"
    return slug[:64]


def load_taxonomy() -> Tuple[Set[str], Set[str], Set[str]]:
    """Load and return sets of valid categories, tags, and features."""
    taxonomy = load_yaml(CATEGORIES_FILE)

    categories = {cat["id"] for cat in taxonomy.get("categories", [])}
    tags = {tag["id"] for tag in taxonomy.get("tags", [])}
    features = {feat["id"] for feat in taxonomy.get("features", [])}

    return categories, tags, features


def validate_schema(data: dict) -> List[str]:
    """Validate data against JSON Schema."""
    schema = load_json(SCHEMA_FILE)
    errors = []

    validator = jsonschema.Draft7Validator(schema)
    for error in validator.iter_errors(data):
        path = " -> ".join(str(p) for p in error.absolute_path) if error.absolute_path else "root"
        errors.append(f"Schema error at {path}: {error.message}")

    return errors


def validate_taxonomy(sites: List[dict], categories: set, tags: set, features: set) -> List[str]:
    """Validate that all categories, tags, and features exist in taxonomy."""
    errors = []

    for i, site in enumerate(sites):
        site_id = site.get("id", f"site[{i}]")

        # Check category
        cat = site.get("category")
        if cat and cat not in categories:
            errors.append(f"{site_id}: Invalid category '{cat}'. Valid: {sorted(categories)}")

        # Check tags
        for tag in site.get("tags", []):
            if tag not in tags:
                errors.append(f"{site_id}: Invalid tag '{tag}'. Valid: {sorted(tags)}")

        # Check features
        for feat in site.get("features", {}).keys():
            if feat not in features:
                errors.append(f"{site_id}: Invalid feature '{feat}'. Valid: {sorted(features)}")

    return errors


def validate_duplicates(sites: List[dict]) -> List[str]:
    """Check for duplicate IDs and canonical domains."""
    errors = []
    seen_ids = {}
    seen_domains = {}

    for i, site in enumerate(sites):
        site_id = site.get("id", f"site[{i}]")
        url = site.get("url", "")
        domain = get_canonical_domain(url)

        # Check ID duplicates
        if site_id in seen_ids:
            errors.append(f"Duplicate ID '{site_id}' at positions {seen_ids[site_id]} and {i}")
        else:
            seen_ids[site_id] = i

        # Check domain duplicates
        if domain in seen_domains:
            other_id = sites[seen_domains[domain]].get("id", f"site[{seen_domains[domain]}]")
            errors.append(f"Duplicate domain '{domain}' in '{site_id}' and '{other_id}'")
        else:
            seen_domains[domain] = i

    return errors


def validate_urls(sites: List[dict]) -> List[str]:
    """Validate URL format and suggest normalizations."""
    errors = []

    for i, site in enumerate(sites):
        site_id = site.get("id", f"site[{i}]")
        url = site.get("url", "")

        if not url:
            errors.append(f"{site_id}: Missing URL")
            continue

        # Check URL format
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https"):
            errors.append(f"{site_id}: Invalid URL scheme '{parsed.scheme}'")

        if not parsed.netloc:
            errors.append(f"{site_id}: Invalid URL - no domain")

        # Check for normalization issues (warning, not error)
        normalized = normalize_url(url)
        if normalized != url:
            print(f"  Warning: {site_id} URL could be normalized: {url} -> {normalized}")

    return errors


def validate_notes(sites: List[dict]) -> List[str]:
    """Validate notes length."""
    errors = []

    for i, site in enumerate(sites):
        site_id = site.get("id", f"site[{i}]")
        notes = site.get("notes", "")

        if notes and len(notes) > 200:
            errors.append(f"{site_id}: Notes exceed 200 characters ({len(notes)} chars)")

    return errors


def check_reachability(site: dict, timeout: float = 5.0) -> Tuple[str, Optional[str]]:
    """
    Check if a site is reachable.

    Returns:
        Tuple of (status, error_message)
        status: "active", "down", "blocked", "flaky"
    """
    url = site.get("url", "")
    headers = {"User-Agent": USER_AGENT}

    try:
        response = requests.get(
            url,
            headers=headers,
            timeout=timeout,
            allow_redirects=True,
            verify=True
        )

        if response.status_code == 200:
            return "active", None
        elif response.status_code in (403, 429, 503):
            return "blocked", f"HTTP {response.status_code}"
        elif response.status_code >= 400:
            return "down", f"HTTP {response.status_code}"
        else:
            return "active", None

    except requests.exceptions.Timeout:
        return "flaky", "Timeout"
    except requests.exceptions.SSLError as e:
        return "down", f"SSL error: {e}"
    except requests.exceptions.ConnectionError as e:
        return "down", f"Connection error: {e}"
    except Exception as e:
        return "flaky", f"Error: {e}"


def ensure_ids(sites: List[dict]) -> List[dict]:
    """Ensure all sites have IDs, generating them if needed."""
    for site in sites:
        if not site.get("id"):
            site["id"] = generate_id(site.get("name", "unknown"), site.get("url", ""))
    return sites


def update_status_check(sites: List[dict], check_all: bool = False) -> List[dict]:
    """
    Update last_checked timestamp and optionally verify reachability.

    Args:
        sites: List of site dictionaries
        check_all: If True, check reachability for all sites

    Returns:
        Updated sites list
    """
    now = datetime.now(timezone.utc).isoformat()

    for site in sites:
        if check_all:
            print(f"  Checking {site.get('id', 'unknown')}...", end=" ", flush=True)
            new_status, error = check_reachability(site)
            current_status = site.get("status", "active")

            if new_status != current_status:
                print(f"{current_status} -> {new_status}" + (f" ({error})" if error else ""))
                site["status"] = new_status
            else:
                print(f"OK ({current_status})")

            site["last_checked"] = now

    return sites


def main():
    parser = argparse.ArgumentParser(description="Validate Test Sites Catalog data")
    parser.add_argument("file", nargs="?", default=str(SITES_FILE), help="Path to sites.yaml")
    parser.add_argument("--check", action="store_true", help="Only validate, don't modify")
    parser.add_argument("--check-reachability", action="store_true", help="Check site reachability")
    parser.add_argument("--fix", action="store_true", help="Auto-fix issues (normalize URLs, add IDs)")
    parser.add_argument("--update-status", action="store_true", help="Update status based on reachability")

    args = parser.parse_args()

    sites_file = Path(args.file)
    if not sites_file.exists():
        print(f"Error: File not found: {sites_file}")
        sys.exit(1)

    print(f"Validating {sites_file}...")

    # Load data
    data = load_yaml(sites_file)
    sites = data.get("sites", [])

    print(f"Found {len(sites)} sites")

    # Load taxonomy
    print("Loading taxonomy...")
    categories, tags, features = load_taxonomy()
    print(f"  Categories: {len(categories)}, Tags: {len(tags)}, Features: {len(features)}")

    # Collect all errors
    all_errors = []

    # Schema validation
    print("Validating schema...")
    schema_errors = validate_schema(data)
    all_errors.extend(schema_errors)
    for err in schema_errors:
        print(f"  ERROR: {err}")

    # Taxonomy validation
    print("Validating taxonomy...")
    taxonomy_errors = validate_taxonomy(sites, categories, tags, features)
    all_errors.extend(taxonomy_errors)
    for err in taxonomy_errors:
        print(f"  ERROR: {err}")

    # Duplicate validation
    print("Checking for duplicates...")
    dup_errors = validate_duplicates(sites)
    all_errors.extend(dup_errors)
    for err in dup_errors:
        print(f"  ERROR: {err}")

    # URL validation
    print("Validating URLs...")
    url_errors = validate_urls(sites)
    all_errors.extend(url_errors)
    for err in url_errors:
        print(f"  ERROR: {err}")

    # Notes validation
    print("Validating notes...")
    notes_errors = validate_notes(sites)
    all_errors.extend(notes_errors)
    for err in notes_errors:
        print(f"  ERROR: {err}")

    # Ensure IDs exist
    if args.fix:
        print("Ensuring all sites have IDs...")
        sites = ensure_ids(sites)
        data["sites"] = sites

    # Reachability checks
    if args.check_reachability or args.update_status:
        print("Checking reachability...")
        sites = update_status_check(sites, check_all=True)
        data["sites"] = sites

    # Save if fixing
    if args.fix or args.update_status:
        print(f"Saving to {sites_file}...")
        save_yaml(sites_file, data)

    # Summary
    print()
    if all_errors:
        print(f"FAILED: {len(all_errors)} validation errors")
        sys.exit(1)
    else:
        print("PASSED: All validations successful")
        sys.exit(0)


if __name__ == "__main__":
    main()
