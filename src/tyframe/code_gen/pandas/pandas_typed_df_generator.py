from typing import Any, override

from tyframe.code_gen.based_typed_df_generator import (
    BasedTypedDfGenerator,
    TypedDfGeneratorConfig,
)
from tyframe.typed_df.base_typed_df import BaseTypedDf
from tyframe.typed_df.pandas import TypedPandasDataFrame


class PandasTypedDfGenerator(BasedTypedDfGenerator):
    """Configuration for the PandasTypedDfGenerator."""

    def __init__(
        self,
        config: TypedDfGeneratorConfig,
        generated_class_suffix: str = 'Pd',
    ) -> None:
        super().__init__(config, generated_class_suffix)

    @override
    def df_library_import(self) -> str:
        return 'import pandas as pd'

    @override
    def default_base_class(self) -> type[BaseTypedDf[Any, Any, Any, Any]]:  # pyright:ignore[reportExplicitAny]
        return TypedPandasDataFrame

    @override
    def col_return_type(self) -> str:
        return 'pd.Series'
