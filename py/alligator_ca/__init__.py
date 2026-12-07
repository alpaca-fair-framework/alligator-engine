"""alligator-ca: correspondence analysis for the Alligator (step 1), in Python."""

from alligator_ca._version import __version__
from alligator_ca.core import (
    SEPARATORS,
    Analysis,
    CaError,
    Options,
    Table,
    analyse,
    build_agt,
    counts_to_agt,
    dates_template,
    read_dates,
    read_table,
)

__all__ = [
    "SEPARATORS",
    "Analysis",
    "CaError",
    "Options",
    "Table",
    "__version__",
    "analyse",
    "build_agt",
    "counts_to_agt",
    "dates_template",
    "read_dates",
    "read_table",
]
