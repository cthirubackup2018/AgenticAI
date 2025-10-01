"""
Comprehensive Test Runner for the Feedback Analysis System.
"""

import subprocess
import sys
from pathlib import Path
import argparse


def print_separator(title="", char="="):
    """Print a separator line."""
    print("\n" + char * 80)
    if title:
        print(f"  {title}")
        print(char * 80)
    print()


def run_unit_tests(verbose=False):
    """Run all unit tests."""
    print_separator("UNIT TESTS")
    
    cmd = ["pytest", "tests/", "-v" if verbose else "-q"]
    
    # Exclude integration tests
    cmd.extend(["-m", "not integration"])
    
    result = subprocess.run(cmd)
    return result.returncode == 0


def run_integration_tests(verbose=False):
    """Run integration tests."""
    print_separator("INTEGRATION TESTS")
    
    cmd = ["pytest", "tests/test_integration.py", "-v" if verbose else "-q"]
    
    result = subprocess.run(cmd)
    return result.returncode == 0


def run_performance_tests(verbose=False):
    """Run performance benchmark tests."""
    print_separator("PERFORMANCE BENCHMARKS")
    
    cmd = ["pytest", "tests/", "-v" if verbose else "-q"]
    cmd.extend(["-m", "performance"])
    
    result = subprocess.run(cmd)
    return result.returncode == 0


def run_accuracy_tests(verbose=False):
    """Run accuracy measurement tests."""
    print_separator("ACCURACY TESTS")
    
    cmd = ["pytest", "tests/", "-v" if verbose else "-q"]
    cmd.extend(["-m", "accuracy"])
    
    result = subprocess.run(cmd)
    return result.returncode == 0


def run_coverage_tests():
    """Run tests with coverage report."""
    print_separator("COVERAGE ANALYSIS")
    
    cmd = [
        "pytest",
        "tests/",
        "--cov=agents",
        "--cov=utils",
        "--cov-report=html",
        "--cov-report=term"
    ]
    
    result = subprocess.run(cmd)
    
    if result.returncode == 0:
        print("\n✅ Coverage report generated in htmlcov/index.html")
    
    return result.returncode == 0


def run_all_tests(verbose=False, coverage=False):
    """Run all test suites."""
    print_separator("RUNNING ALL TESTS", "=")
    
    results = {}
    
    # Unit tests
    print("Running unit tests...")
    results['unit'] = run_unit_tests(verbose)
    
    # Integration tests
    print("\nRunning integration tests...")
    results['integration'] = run_integration_tests(verbose)
    
    # Performance tests
    print("\nRunning performance tests...")
    results['performance'] = run_performance_tests(verbose)
    
    # Coverage (if requested)
    if coverage:
        print("\nRunning coverage analysis...")
        results['coverage'] = run_coverage_tests()
    
    # Summary
    print_separator("TEST SUMMARY", "=")
    
    total = len(results)
    passed = sum(1 for r in results.values() if r)
    
    print(f"Test Suites: {passed}/{total} passed\n")
    
    for suite, result in results.items():
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"  {suite.capitalize():20s}: {status}")
    
    print()
    
    return all(results.values())


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Run tests for the Feedback Analysis System"
    )
    parser.add_argument(
        '--suite',
        choices=['all', 'unit', 'integration', 'performance', 'accuracy', 'coverage'],
        default='all',
        help='Test suite to run (default: all)'
    )
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Verbose output'
    )
    parser.add_argument(
        '--coverage',
        action='store_true',
        help='Include coverage analysis'
    )
    
    args = parser.parse_args()
    
    print("\n" + "🧪" * 40)
    print(" " * 20 + "TEST RUNNER")
    print("🧪" * 40 + "\n")
    
    # Run selected suite
    if args.suite == 'all':
        success = run_all_tests(args.verbose, args.coverage)
    elif args.suite == 'unit':
        success = run_unit_tests(args.verbose)
    elif args.suite == 'integration':
        success = run_integration_tests(args.verbose)
    elif args.suite == 'performance':
        success = run_performance_tests(args.verbose)
    elif args.suite == 'accuracy':
        success = run_accuracy_tests(args.verbose)
    elif args.suite == 'coverage':
        success = run_coverage_tests()
    
    if success:
        print("\n✅ All tests passed!\n")
        sys.exit(0)
    else:
        print("\n❌ Some tests failed.\n")
        sys.exit(1)


if __name__ == "__main__":
    main()

