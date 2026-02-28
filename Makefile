# ============================================================================
# AI Smart Interview Coach - Makefile
# Cross-platform commands for project management
# ============================================================================

.PHONY: help setup install run test clean check-env deactivate

# Detect OS
UNAME_S := $(shell uname -s)
ifeq ($(UNAME_S),Linux)
    PYTHON := python3
    VENV_BIN := venv/bin
    ACTIVATE := source venv/bin/activate
endif
ifeq ($(UNAME_S),Darwin)
    PYTHON := python3
    VENV_BIN := venv/bin
    ACTIVATE := source venv/bin/activate
endif
ifeq ($(OS),Windows_NT)
    PYTHON := python
    VENV_BIN := venv\Scripts
    ACTIVATE := venv\Scripts\activate
endif

help: ## Show this help message
	@echo "============================================================================"
	@echo "  AI Smart Interview Coach - Available Commands"
	@echo "============================================================================"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'
	@echo ""

setup: ## Run automated setup (creates venv and installs dependencies)
	@echo "Running setup..."
ifeq ($(OS),Windows_NT)
	@setup.bat
else
	@chmod +x setup.sh
	@./setup.sh
endif

install: ## Install dependencies (assumes venv is activated)
	@echo "Installing dependencies..."
	@$(PYTHON) -m pip install --upgrade pip
	@$(PYTHON) -m pip install -r requirements.txt

run: ## Run the Streamlit application
	@echo "Starting application..."
ifeq ($(OS),Windows_NT)
	@run.bat
else
	@chmod +x run.sh
	@./run.sh
endif

test: ## Run environment validation checks
	@echo "Running environment checks..."
	@$(PYTHON) check_env.py

check-env: test ## Alias for test

clean: ## Clean temporary files and caches
	@echo "Cleaning temporary files..."
	@find . -type d -name "__pycache__" -exec rm -r {} + 2>/dev/null || true
	@find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@find . -type f -name "*.pyo" -delete 2>/dev/null || true
	@find . -type f -name "*.log" -delete 2>/dev/null || true
	@rm -f voice.wav 2>/dev/null || true
	@echo "Clean complete!"

clean-all: clean ## Clean everything including venv (use with caution!)
	@echo "Removing virtual environment..."
	@rm -rf venv 2>/dev/null || true
	@rm -rf .deepface 2>/dev/null || true
	@rm -rf models/* 2>/dev/null || true
	@rm -rf logs/* 2>/dev/null || true
	@echo "Complete clean finished!"

update: ## Update all dependencies to latest versions
	@echo "Updating dependencies..."
	@$(PYTHON) -m pip install --upgrade -r requirements.txt

venv: ## Create virtual environment only
	@echo "Creating virtual environment..."
	@$(PYTHON) -m venv venv
	@echo "Virtual environment created!"
	@echo "Activate it with: $(ACTIVATE)"

deactivate: ## Show how to deactivate virtual environment
	@echo "To deactivate virtual environment:"
ifeq ($(OS),Windows_NT)
	@echo "  deactivate"
else
	@echo "  deactivate"
endif
