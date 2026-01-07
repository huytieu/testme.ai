# Test Sites Catalog - Taxonomy

> Complete reference for categories, tags, and feature flags.

<!-- This file is auto-generated. Do not edit directly. -->
<!-- Last updated: 2026-01-07 05:43 UTC -->

## Categories

Each site must have exactly one primary category.

| ID | Name | Description |
|----|------|-------------|
| `e-commerce` | E-Commerce | Online shopping, product catalogs, checkout flows |
| `social-media` | Social Media | Social networking platforms and content sharing |
| `news-media` | News & Media | News outlets, blogs, and media publications |
| `finance` | Finance | Banking, payments, and financial services |
| `productivity` | Productivity | Tools for work, collaboration, and organization |
| `entertainment` | Entertainment | Streaming, gaming, and entertainment platforms |
| `education` | Education | Learning platforms, courses, and educational resources |
| `government` | Government | Government services and public sector sites |
| `healthcare` | Healthcare | Health information and medical services |
| `travel` | Travel | Travel booking, maps, and tourism |
| `utilities` | Utilities | Web utilities, tools, and reference sites |
| `apis-data` | APIs & Data | Public APIs, data sources, and developer tools |
| `test-sandbox` | Test Sandboxes | Sites explicitly designed for testing |

## Tags

Sites can have multiple tags for classification.

| ID | Description |
|----|-------------|
| `forms` | Contains forms for data input |
| `authentication` | Has login/registration functionality |
| `search` | Has search functionality |
| `pagination` | Contains paginated content |
| `infinite-scroll` | Uses infinite scrolling |
| `dynamic-content` | Content loaded dynamically via JavaScript |
| `static-content` | Primarily static HTML content |
| `api-driven` | Heavily relies on API calls |
| `spa` | Single Page Application |
| `mpa` | Multi-Page Application |
| `responsive` | Mobile-responsive design |
| `accessibility` | Strong accessibility features |
| `images` | Heavy image content |
| `video` | Video content |
| `audio` | Audio content |
| `documents` | Document viewing/download |
| `data-tables` | Tabular data displays |
| `charts` | Data visualizations and charts |
| `maps` | Geographic maps |
| `real-time` | Real-time data updates |
| `cors-enabled` | CORS headers allow cross-origin requests |
| `rate-limited` | Known to rate limit requests |
| `captcha` | Uses CAPTCHA challenges |
| `cookies-required` | Requires cookies to function |
| `javascript-required` | Requires JavaScript to function |
| `webdriver-friendly` | Works well with WebDriver automation |
| `open-source` | Open source project |
| `public-api` | Offers public API access |
| `demo-data` | Contains demo/sample data |
| `practice-target` | Intended for testing/practice |
| `needs_review` | Newly discovered, needs human review |

## Feature Flags

Boolean attributes that describe site capabilities.

| ID | Description |
|----|-------------|
| `requires_login` | Requires account login for core functionality |
| `has_captcha` | Uses CAPTCHA or bot detection |
| `has_api` | Provides API access |
| `mobile_app` | Has companion mobile app |
| `ssl_only` | HTTPS enforced |
| `allows_automation` | Explicitly allows automation/testing |
| `has_robots_txt` | Has robots.txt file |
| `gdpr_compliant` | GDPR compliance mechanisms visible |
| `cookie_consent` | Shows cookie consent dialogs |
| `two_factor` | Supports 2FA |

---

## Usage Guidelines

### Choosing a Category

- Pick the **primary purpose** of the site
- If a site spans multiple domains (e.g., e-commerce + social), choose the dominant one
- Use `test-sandbox` only for sites explicitly designed for testing

### Choosing Tags

- Add tags that describe **technical characteristics** (forms, pagination, SPA)
- Add tags that describe **content types** (images, video, data-tables)
- Use `practice-target` for sites intended for testing practice
- Use `needs_review` for newly discovered sites pending verification

### Setting Features

- Only set features to `true` when the feature is clearly present
- `requires_login` = core functionality is gated behind auth
- `allows_automation` = site has explicit policy allowing automation
- `has_captcha` = site uses CAPTCHA on key flows