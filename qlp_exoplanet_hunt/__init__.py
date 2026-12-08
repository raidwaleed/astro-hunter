"""Self-contained TESS QLP FFI M/K-dwarf exoplanet transit hunt package."""

from .config import configure_environment

configure_environment()

__version__ = "1.0.0"

__all__ = ["configure_environment", "__version__"]
