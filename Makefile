# Makefile for Burp Auto Framework Enhanced Edition
# Simplifies common development and deployment tasks

# Variables
PYTHON := python3
PIP := pip
PROJECT_NAME := burp-auto
VENV_NAME := venv
VENV_BIN := $(VENV_NAME)/bin
PYTHON_VENV := $(VENV_BIN)/python
PIP_VENV := $(VENV_BIN)/pip

# Default target
.DEFAULT_GOAL := help

# Help target
.PHONY: help
help: ## Show this help message
	@echo "$(PROJECT_NAME) - Enhanced Edition"
	@echo ""
	@echo "Usage:"
	@echo "  make [target]"
	@echo ""
	@echo "Targets:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'

# Setup targets
.PHONY: setup
setup: ## Set up the development environment
	@echo "Setting up development environment..."
	$(PYTHON) -m venv $(VENV_NAME)
	$(PIP_VENV) install --upgrade pip setuptools wheel
	$(PIP_VENV) install -r requirements-enhanced.txt
	$(PYTHON_VENV) -m playwright install-deps
	$(PYTHON_VENV) -m playwright install chromium firefox webkit
	@echo "Development environment setup complete!"

.PHONY: setup-full
setup-full: setup ## Set up the full development environment including all optional dependencies
	@echo "Setting up full development environment..."
	$(PIP_VENV) install -r requirements-dev.txt
	@echo "Full development environment setup complete!"

# Development targets
.PHONY: dev
dev: ## Start development server
	@echo "Starting development server..."
	$(PYTHON_VENV) main.py

.PHONY: demo
demo: ## Run the enhanced demonstration
	@echo "Running enhanced demonstration..."
	$(PYTHON_VENV) scripts/demo_enhanced.py

.PHONY: demo-scan
demo-scan: ## Run the integrated scan demonstration
	@echo "Running integrated scan demonstration..."
	$(PYTHON_VENV) scripts/demo_enhanced.py --scan-only

# Testing targets
.PHONY: test
test: ## Run all tests
	@echo "Running all tests..."
	$(PYTHON_VENV) -m pytest tests/ -v

.PHONY: test-unit
test-unit: ## Run unit tests
	@echo "Running unit tests..."
	$(PYTHON_VENV) -m pytest tests/unit/ -v

.PHONY: test-integration
test-integration: ## Run integration tests
	@echo "Running integration tests..."
	$(PYTHON_VENV) -m pytest tests/integration/ -v

.PHONY: test-coverage
test-coverage: ## Run tests with coverage report
	@echo "Running tests with coverage..."
	$(PYTHON_VENV) -m pytest tests/ --cov=abbh --cov-report=html --cov-report=term

# Linting targets
.PHONY: lint
lint: ## Run code linting
	@echo "Running code linting..."
	$(PYTHON_VENV) -m flake8 abbh/

.PHONY: format
format: ## Format code with black
	@echo "Formatting code with black..."
	$(PYTHON_VENV) -m black abbh/

.PHONY: type-check
type-check: ## Run type checking
	@echo "Running type checking..."
	$(PYTHON_VENV) -m mypy abbh/

# Documentation targets
.PHONY: docs
docs: ## Generate documentation
	@echo "Generating documentation..."
	# Add documentation generation commands here

.PHONY: docs-serve
docs-serve: ## Serve documentation locally
	@echo "Serving documentation locally..."
	# Add documentation serving commands here

# Clean targets
.PHONY: clean
clean: ## Clean build artifacts and temporary files
	@echo "Cleaning build artifacts..."
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*~" -delete
	find . -type f -name ".*~" -delete

.PHONY: clean-all
clean-all: clean ## Clean everything including virtual environment
	@echo "Cleaning everything including virtual environment..."
	rm -rf $(VENV_NAME)/
	rm -rf output/
	rm -rf logs/
	rm -rf .pytest_cache/
	rm -rf .mypy_cache/
	rm -rf htmlcov/
	rm -rf coverage.xml

# Docker targets
.PHONY: docker-build
docker-build: ## Build Docker image
	@echo "Building Docker image..."
	docker build -t $(PROJECT_NAME) .

.PHONY: docker-run
docker-run: ## Run Docker container
	@echo "Running Docker container..."
	docker run -it --rm $(PROJECT_NAME)

# Release targets
.PHONY: release
release: ## Create a new release
	@echo "Creating new release..."
	# Add release creation commands here

.PHONY: release-major
release-major: ## Create a major release
	@echo "Creating major release..."
	# Add major release commands here

.PHONY: release-minor
release-minor: ## Create a minor release
	@echo "Creating minor release..."
	# Add minor release commands here

.PHONY: release-patch
release-patch: ## Create a patch release
	@echo "Creating patch release..."
	# Add patch release commands here

# Security targets
.PHONY: security-audit
security-audit: ## Run security audit
	@echo "Running security audit..."
	$(PYTHON_VENV) -m pip-audit .

.PHONY: security-scan
security-scan: ## Run security scanning
	@echo "Running security scanning..."
	# Add security scanning commands here

# Performance targets
.PHONY: profile
profile: ## Run performance profiling
	@echo "Running performance profiling..."
	# Add profiling commands here

.PHONY: benchmark
benchmark: ## Run benchmarks
	@echo "Running benchmarks..."
	# Add benchmark commands here

# Utility targets
.PHONY: install-hooks
install-hooks: ## Install git pre-commit hooks
	@echo "Installing git pre-commit hooks..."
	$(PYTHON_VENV) -m pre_commit install

.PHONY: update-deps
update-deps: ## Update dependencies
	@echo "Updating dependencies..."
	$(PIP_VENV) install --upgrade -r requirements-enhanced.txt

.PHONY: freeze-deps
freeze-deps: ## Freeze current dependencies
	@echo "Freezing current dependencies..."
	$(PIP_VENV) freeze > requirements-freeze.txt

# Scan targets
.PHONY: scan-testphp
scan-testphp: ## Run scan on testphp.vulnweb.com
	@echo "Running scan on testphp.vulnweb.com..."
	$(PYTHON_VENV) main.py scan http://testphp.vulnweb.com/

.PHONY: scan-example
scan-example: ## Run scan on example.com
	@echo "Running scan on example.com..."
	$(PYTHON_VENV) main.py scan https://example.com/

.PHONY: scan-custom
scan-custom: ## Run scan with custom target (set TARGET_URL environment variable)
	@if [ -z "$(TARGET_URL)" ]; then \
		echo "Error: TARGET_URL environment variable not set"; \
		echo "Usage: TARGET_URL=https://example.com make scan-custom"; \
		exit 1; \
	fi
	@echo "Running scan on $(TARGET_URL)..."
	$(PYTHON_VENV) main.py scan $(TARGET_URL)

# Status targets
.PHONY: status
status: ## Show system status
	@echo "Showing system status..."
	$(PYTHON_VENV) main.py status

# Help target
.PHONY: version
version: ## Show project version
	@echo "$(PROJECT_NAME) Enhanced Edition"
	@echo "Version: 1.0.0"

# Install target
.PHONY: install
install: ## Install the package in development mode
	@echo "Installing package in development mode..."
	$(PIP_VENV) install -e .

# Uninstall target
.PHONY: uninstall
uninstall: ## Uninstall the package
	@echo "Uninstalling package..."
	$(PIP_VENV) uninstall $(PROJECT_NAME) -y

# Upgrade target
.PHONY: upgrade
upgrade: ## Upgrade the package
	@echo "Upgrading package..."
	$(PIP_VENV) install --upgrade -e .

# List all targets
.PHONY: list
list: ## List all available targets
	@echo "Available targets:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-20s %s\n", $$1, $$2}'