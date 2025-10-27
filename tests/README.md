# Testing Guide

## Overview

The test suite is organized into three main categories:

### Core System Tests (`test_system.py`)
- Chatbot initialization
- Session memory functionality  
- Basic conversation handling
- Environment setup verification

### Enhanced System Tests (`test_enhanced_system.py`)
- Visualization capabilities
- Translation features
- Advanced data analysis
- Multi-language support

### Report Generation Tests (`test_report_generation.py`)
- PDF report creation
- Concise reporting functionality
- Report trigger phrases
- Output file validation

## Running Tests

### Quick Start
```bash
# Install testing dependencies
pip install pytest pytest-asyncio pytest-cov

# Run all tests
python run_tests.py

# Run with coverage
python run_tests.py --coverage

# Quick smoke tests only
python run_tests.py --quick
```

### Advanced Usage
```bash
# Run specific test file
python -m pytest tests/test_system.py -v

# Run specific test function
python -m pytest tests/test_system.py::test_initialization -v

# Run with detailed output
python -m pytest tests/ -v --tb=long
```

## Test Configuration

- **pytest.ini**: Main pytest configuration
- **tests/__init__.py**: Test package initialization
- **run_tests.py**: Comprehensive test runner with options

## Test Environment

Tests require:
- Valid `.env` file with API keys
- S3 access credentials (for data tests)
- OpenAI API access

For local testing without external dependencies, some tests may be skipped automatically.