"""Example of a user-defined base class for the generated typed wrappers.

Subclass ``TypedPolarsDataFrame`` (keep it generic over the model type), add your own
methods, then point the generator at it via ``typed_df_base_class`` in the config
file (see ``src/examples/config_custom_base.yaml``). Every generated wrapper then
inherits from your class — here, a ``read_csv`` loader — see the "Subclassing
wrappers" section in the README.
"""

from pathlib import Path
from typing import Any, Self

import polars as pl

from tyframe.base_df_model.base_df_model import BaseDfModel
from tyframe.typed_df.polars.typed_polars import TypedPolarsDataFrame
from tyframe.validation.polars import PolarsValidator


class CsvPolarsDataFrame[
    ModelType: BaseDfModel[Any],  # pyright:ignore[reportExplicitAny]
](TypedPolarsDataFrame[ModelType]):
    """Base for generated wrappers that can also load themselves from a CSV file."""

    @classmethod
    def read_csv(
        cls,
        path: str | Path,
        validator: PolarsValidator | None = None,
        **kwargs: Any,  # pyright:ignore[reportExplicitAny]  # forwarded to pl.read_csv
    ) -> Self:
        """Load a CSV file and return it as a validated typed dataframe."""
        return cls(pl.read_csv(path, **kwargs), validator or PolarsValidator())
