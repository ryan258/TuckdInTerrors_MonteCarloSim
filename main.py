"""Checkout launcher. Installed entry point: run-sim."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / 'src'))
from tuck_in_terrors_sim.cli import main_cli

if __name__ == '__main__':
    raise SystemExit(main_cli())
