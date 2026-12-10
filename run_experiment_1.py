"""Run the experiment with reproducible Python set iteration."""
import os
import subprocess
import sys
from pathlib import Path

if __name__ == '__main__':
    subprocess.run([sys.executable, str(Path(__file__).resolve().parent / 'src' / 'benchmark.py')],
                   env={**os.environ, 'PYTHONHASHSEED': '0'}, check=True)
