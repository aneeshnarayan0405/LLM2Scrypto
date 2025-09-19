.PHONY: help install test demo clean ui build setup test-api

# Default target
help:
	@echo "Available commands:"
	@echo "  setup      - Interactive setup with API key guidance"
	@echo "  install    - Install all dependencies (Python + Rust)"
	@echo "  test-api   - Test Gemini API integration"
	@echo "  test       - Run Scrypto tests"
	@echo "  demo       - Run the full demonstration (auto-generation)"
	@echo "  ui         - Launch the Streamlit web interface"
	@echo "  build      - Build Scrypto packages"
	@echo "  clean      - Clean all build artifacts and generated files"

# Install all dependencies
install:
	@echo "Installing Rust dependencies..."
	cargo check
	@echo "Installing Python dependencies..."
	pip install -r requirements.txt
	@echo "Dependencies installed successfully!"

# Setup development environment with guided API key setup
setup: 
	@echo "Running setup helper..."
	python scripts/setup_helper.py

# Test Gemini API integration
test-api:
	@echo "Testing Gemini API connection..."
	python scripts/test_api.py

# Run Scrypto tests
test:
	@echo "Running Scrypto tests..."
	cargo test

# Build Scrypto packages
build:
	@echo "Building Scrypto packages..."
	cargo build

# Run the full demonstration
demo:
	@echo "Running Scrypto LLM demonstration..."
	@echo "This will generate blueprints and test them automatically..."
	python scripts/auto_gen.py

# Launch Streamlit UI
ui:
	@echo "Launching Streamlit web interface..."
	@echo "Open your browser to http://localhost:8501"
	streamlit run ui/ui.py

# Clean all generated files and build artifacts
clean:
	@echo "Cleaning build artifacts..."
	cargo clean
	@if exist target rmdir /s /q target
	@if exist output\*.rs del /q output\*.rs
	@if exist results.json del results.json
	@if exist __pycache__ rmdir /s /q __pycache__
	@echo "Clean complete!"

# Quick validation of the entire system
validate: build test
	@echo "System validation complete!"
	@echo "✅ Cargo build successful"
	@echo "✅ Tests pass"

# Development workflow
dev: clean install build test
	@echo "Development environment ready!"
	@echo "Run 'make demo' to test LLM generation"
	@echo "Run 'make ui' to launch web interface"