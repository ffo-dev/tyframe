from typing import Any, override

from tyframe.code_gen.based_typed_df_generator import (
    BasedTypedDfGenerator,
    TypedDfGeneratorConfig,
)
from tyframe.typed_df.base_typed_df import BaseTypedDf
from tyframe.typed_df.polars import TypedLazyPolarsDataFrame, TypedPolarsDataFrame


class PolarsTypedDfGenerator(BasedTypedDfGenerator):
    """Configuration for the PolarsTypedDfGenerator."""

    def __init__(
        self,
        config: TypedDfGeneratorConfig,
        generated_class_suffix: str = 'Pl',
    ) -> None:
        super().__init__(config, generated_class_suffix)

    @override
    def df_library_import(self) -> str:
        return 'import polars as pl'

    @override
    def default_base_class(self) -> type[BaseTypedDf[Any, Any, Any, Any]]:  # pyright:ignore[reportExplicitAny]
        return TypedPolarsDataFrame

    @override
    def col_return_type(self) -> str:
        return 'pl.Series'


class LazyPolarsTypedDfGenerator(BasedTypedDfGenerator):
    """Configuration for the PolarsTypedDfGenerator."""

    def __init__(
        self,
        config: TypedDfGeneratorConfig,
        generated_class_suffix: str = 'Lpl',
    ) -> None:
        super().__init__(config, generated_class_suffix)

    @override
    def df_library_import(self) -> str:
        return 'import polars as pl'

    @override
    def default_base_class(self) -> type[BaseTypedDf[Any, Any, Any, Any]]:  # pyright:ignore[reportExplicitAny]
        return TypedLazyPolarsDataFrame

    @override
    def col_return_type(self) -> str:
        return 'pl.Series'

    @override
    def get_df_column(self, col_name: str) -> str:
        return f'return self._df.select(self.{col_name}).collect().to_series()'
