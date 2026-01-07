# Test Sites Catalog

A curated collection of real websites for software testing, organized by category and tagged for easy discovery.

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Validate the catalog
make validate

# Generate documentation
make generate
```

## Documentation

- **[Site Catalog](docs/README.generated.md)** - Browse all sites by category
- **[Taxonomy Reference](docs/categories.generated.md)** - Categories, tags, and features
- **[Contributing Guide](docs/CONTRIBUTING.md)** - How to add sites
- **[Ethics Guidelines](docs/ETHICS.md)** - Responsible use guidelines

## Data Files

| File | Description |
|------|-------------|
| `data/sites.yaml` | Canonical site data (edit this) |
| `data/categories.yaml` | Taxonomy definitions |
| `data/schema.json` | JSON Schema for validation |
| `data/exports/` | Generated exports (JSON, CSV, NDJSON) |

## Adding a Site

**Option 1: GitHub Issue** (easiest)
1. Open a [new issue](../../issues/new?template=add-site.yml)
2. Fill out the form
3. A PR will be created automatically

**Option 2: Direct PR**
1. Fork the repository
2. Edit `data/sites.yaml`
3. Run `make validate`
4. Submit a PR

## Commands

```bash
make install            # Install dependencies
make validate           # Validate sites.yaml
make generate           # Generate docs and exports
make discover           # Discover new sites (dry run)
make check-reachability # Check all sites (slow)
make all                # Validate + generate
```

## Automation

- **Validation** runs on every PR
- **Documentation** regenerates on merge to main
- **Discovery** runs weekly to find new candidates

## License

MIT License - see [LICENSE](LICENSE)

---

*See [docs/README.generated.md](docs/README.generated.md) for the full site catalog.*
