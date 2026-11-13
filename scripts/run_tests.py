#!/usr/bin/env python3
"""
Unified Test Runner for HARSH4885-svg Profile Repository
Executes all unit test suites across all script subdirectories.
"""

import sys
import unittest
from pathlib import Path

def main():
    base_dir = Path(__file__).resolve().parent
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    test_files = [
        base_dir / "github-stats" / "test_stats.py",
        base_dir / "code-activity" / "test_loc.py",
        base_dir / "quote-updater" / "test_quote.py",
        base_dir / "music-player" / "test_music_player.py",
    ]

    print("=" * 70)
    print("♟  HARSH4885-svg Profile Test Suite Runner")
    print("=" * 70)

    for test_file in test_files:
        if not test_file.exists():
            print(f"❌ Missing test file: {test_file}", file=sys.stderr)
            sys.exit(1)

        test_dir = str(test_file.parent)
        if test_dir not in sys.path:
            sys.path.insert(0, test_dir)

        module_name = test_file.stem
        module = __import__(module_name)
        file_suite = loader.loadTestsFromModule(module)
        suite.addTests(file_suite)
        print(f"  • Loaded {file_suite.countTestCases():2d} tests from {test_file.relative_to(base_dir)}")

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    print("=" * 70)
    if result.wasSuccessful():
        print(f"✅ ALL {result.testsRun} TESTS PASSED SUCCESSFULLY.")
        sys.exit(0)
    else:
        print(f"❌ TESTS FAILED: {len(result.failures)} failures, {len(result.errors)} errors.", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
