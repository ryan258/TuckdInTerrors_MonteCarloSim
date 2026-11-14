"""Compatibility launcher for the local workbench; Flask is no longer required."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from tuck_in_terrors_sim.web import serve
if __name__ == '__main__':
    serve(port=8765)
