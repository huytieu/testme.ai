# Test Sites Catalog - Makefile

.PHONY: help install validate generate discover check-reachability clean

# Default target
help:
	@echo "Test Sites Catalog - Available Commands"
	@echo ""
	@echo "  make install           Install Python dependencies"
	@echo "  make validate          Validate sites.yaml against schema and taxonomy"
	@echo "  make generate          Generate documentation and exports"
	@echo "  make discover          Discover new sites (dry run)"
	@echo "  make check-reachability Check site reachability (slow)"
	@echo "  make all               Run validate + generate"
	@echo "  make clean             Remove generated files"
	@echo ""

# Install dependencies
install:
	pip install -r requirements.txt

# Validate data files
validate:
	python scripts/validate.py --check data/sites.yaml

# Generate documentation and exports
generate:
	python scripts/generate_docs.py

# Discover new sites (dry run by default)
discover:
	python scripts/discover.py --dry-run

# Check reachability of all sites
check-reachability:
	python scripts/validate.py --check-reachability data/sites.yaml

# Run both validate and generate
all: validate generate

# Clean generated files
clean:
	rm -f docs/README.generated.md
	rm -f docs/categories.generated.md
	rm -rf data/exports/
