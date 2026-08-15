#!/usr/bin/env python3
"""
Test runner script for AI SQL Assistant backend test suite.
"""

import unittest
import sys
from pathlib import Path

# Set project root in path
tests_dir = Path(__file__).resolve().parent
backend_dir = tests_dir.parent
root_dir = backend_dir.parent
sys.path.insert(0, str(backend_dir))
sys.path.insert(0, str(root_dir))

def run_all_tests():
    print("=" * 70)
    print("AI SQL Assistant - Running Backend API Test Suite")
    print("=" * 70)
    
    loader = unittest.TestLoader()
    suite = loader.discover(start_dir=str(tests_dir), pattern="test_*.py")
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    print("-" * 70)
    if result.wasSuccessful():
        print(f"[SUCCESS] All {result.testsRun} tests passed successfully!")
        return 0
    else:
        print(f"[FAIL] {len(result.failures)} failures, {len(result.errors)} errors out of {result.testsRun} tests.")
        return 1

if __name__ == "__main__":
    sys.exit(run_all_tests())
