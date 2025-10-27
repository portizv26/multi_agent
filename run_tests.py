#!/usr/bin/env python3
"""
Comprehensive test runner for the Mining Equipment Maintenance Multi-Agent System.

Usage:
    python run_tests.py           # Run all tests
    python run_tests.py -v        # Verbose output
    python run_tests.py --quick   # Quick smoke tests only
    python run_tests.py --report  # Include report generation tests
"""

import asyncio
import argparse
import sys
import subprocess
from pathlib import Path

def main():
    parser = argparse.ArgumentParser(description="Test runner for multi-agent maintenance system")
    parser.add_argument("-v", "--verbose", action="store_true", help="Verbose output")
    parser.add_argument("--quick", action="store_true", help="Run quick smoke tests only")
    parser.add_argument("--report", action="store_true", help="Include report generation tests")
    parser.add_argument("--coverage", action="store_true", help="Generate coverage report")
    
    args = parser.parse_args()
    
    print("🧪 Mining Equipment Maintenance System - Test Suite")
    print("=" * 55)
    
    # Determine which tests to run
    if args.quick:
        test_files = ["tests/test_system.py::test_initialization"]
        print("Running quick smoke tests...")
    elif args.report:
        test_files = ["tests/"]
        print("Running all tests including report generation...")
    else:
        test_files = ["tests/test_system.py", "tests/test_enhanced_system.py"]
        print("Running core functionality tests...")
    
    # Build pytest command
    cmd = ["python", "-m", "pytest"]
    cmd.extend(test_files)
    
    if args.verbose:
        cmd.append("-v")
    
    if args.coverage:
        cmd.extend(["--cov=.", "--cov-report=html"])
    
    cmd.extend(["--tb=short"])
    
    # Run tests
    print(f"Executing: {' '.join(cmd)}")
    print("-" * 55)
    
    try:
        result = subprocess.run(cmd, cwd=Path(__file__).parent)
        
        if result.returncode == 0:
            print("\n✅ All tests passed!")
            if args.coverage:
                print("📊 Coverage report generated in htmlcov/")
        else:
            print(f"\n❌ Tests failed with exit code {result.returncode}")
            sys.exit(result.returncode)
            
    except KeyboardInterrupt:
        print("\n⚠️ Tests interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 Error running tests: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()