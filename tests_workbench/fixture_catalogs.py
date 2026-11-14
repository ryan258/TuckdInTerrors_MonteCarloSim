"""Explicit historical catalogs for fixed older gameplay contracts."""
from pathlib import Path
from tuck_in_terrors_sim.catalog import Catalog


def legacy_loop_catalog():
    # Freeze the entire catalog, including the earlier duplicate Last Thread.
    # A legacy fixture must not silently inherit later card redesigns.
    return Catalog.load(Path(__file__).parent/'fixtures/catalog-1.10')
