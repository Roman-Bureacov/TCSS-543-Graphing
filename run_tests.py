"""Run all algorithm correctness tests from the project root."""
import sys
import unittest
from pathlib import Path


def main():
    root = Path(__file__).resolve().parent
    sys.path.insert(0, str(root / 'src'))
    test_dir = root / 'test'
    if not test_dir.is_dir():
        print(f'Test directory not found: {test_dir}', file=sys.stderr)
        return 1

    suite = unittest.defaultTestLoader.discover(
        str(test_dir), pattern='*_test.py'
    )
    if suite.countTestCases() == 0:
        print('No tests found.', file=sys.stderr)
        return 1

    result = unittest.TextTestRunner(verbosity=2).run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == '__main__':
    sys.exit(main())
