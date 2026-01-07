# Contributing to Test Sites Catalog

Thank you for your interest in contributing to the Test Sites Catalog! This document explains how to add sites and contribute to the project.

## Ways to Contribute

### 1. Submit a Site via GitHub Issue (Recommended for most users)

The easiest way to add a site is through our issue form:

1. Go to [Issues](../../issues) and click "New Issue"
2. Select "Add a Site" template
3. Fill out the form with site details
4. Submit the issue

Our automation will create a PR for review. A maintainer will verify and merge it.

### 2. Submit a Site via Direct PR (For contributors)

If you're comfortable with Git:

1. Fork the repository
2. Edit `data/sites.yaml` to add your site entry
3. Run validation locally: `make validate`
4. Submit a PR

## Site Entry Format

Each site in `data/sites.yaml` must follow this format:

```yaml
- id: example-store          # Unique slug (auto-generated if omitted)
  name: Example Store        # Human-readable name (required)
  url: https://example.com   # Full URL, https preferred (required)
  category: e-commerce       # Primary category (required)
  tags:                      # Array of tags (optional)
    - forms
    - authentication
    - responsive
  features:                  # Boolean feature flags (optional)
    requires_login: false
    has_api: true
    allows_automation: true
  notes: Brief description   # Max 200 characters (optional)
  added_by: your-github-handle
  status: active             # active, flaky, down, or blocked
```

## Choosing a Category

Pick the **primary purpose** of the site. Available categories:

| Category | Use for |
|----------|---------|
| `e-commerce` | Online shopping, product catalogs |
| `social-media` | Social networking platforms |
| `news-media` | News outlets, blogs, media sites |
| `finance` | Banking, payments, financial services |
| `productivity` | Work tools, collaboration apps |
| `entertainment` | Streaming, gaming, entertainment |
| `education` | Learning platforms, tutorials |
| `government` | Government services, public sector |
| `healthcare` | Health information, medical services |
| `travel` | Travel booking, maps, tourism |
| `utilities` | Web utilities, tools, references |
| `apis-data` | Public APIs, data sources |
| `test-sandbox` | Sites explicitly designed for testing |

Only use `test-sandbox` for sites that explicitly exist for testing practice.

## Choosing Tags

Add tags that describe **technical characteristics**. Common tags:

**Functional:**
- `forms` - Has input forms
- `authentication` - Has login functionality
- `search` - Has search feature
- `pagination` - Paginated content
- `infinite-scroll` - Uses infinite scrolling
- `dynamic-content` - JavaScript-loaded content

**Content:**
- `images` - Heavy image content
- `video` - Video content
- `data-tables` - Tabular data displays
- `charts` - Data visualizations

**Technical:**
- `spa` - Single Page Application
- `responsive` - Mobile-responsive
- `public-api` - Offers API access
- `cors-enabled` - Allows cross-origin requests

See [categories.generated.md](categories.generated.md) for the complete list.

## Setting Features

Feature flags are boolean values. Only set to `true` when clearly applicable:

| Feature | Meaning |
|---------|---------|
| `requires_login` | Core functionality requires account |
| `has_api` | Provides API access |
| `allows_automation` | Explicitly permits automation |
| `has_captcha` | Uses CAPTCHA on key flows |
| `ssl_only` | HTTPS enforced |
| `cookie_consent` | Shows cookie consent dialogs |

## What We Accept

**Good candidates:**
- Public websites accessible without payment
- Sites useful for testing various UI patterns
- Sites with interesting technical characteristics
- Official demo/sandbox sites for testing
- Public APIs with documentation

**Not accepted:**
- Private/internal sites
- Sites requiring paid accounts for any functionality
- Adult content
- Illegal content
- Sites that explicitly prohibit automation
- Duplicate entries (same domain)

## Validation

Before submitting, run local validation:

```bash
# Install dependencies
pip install -r requirements.txt

# Validate
make validate

# Or directly
python scripts/validate.py --check data/sites.yaml
```

## Code of Conduct

- Be respectful in all interactions
- Follow the [Ethics Guidelines](ETHICS.md)
- Don't submit malicious or inappropriate sites
- Don't submit sites you don't have permission to share

## Questions?

Open an issue with the "question" label if you need help.

---

Thank you for contributing!
