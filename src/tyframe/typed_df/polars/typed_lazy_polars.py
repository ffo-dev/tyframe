from abc import ABCMeta
from collections.abc import Iterable
from typing import Any, Self, override

import polars as pl
from polars._typing import IntoExpr, IntoExprColumn, JoinStrategy

from tyframe.base_df_model.base_df_model import BaseDfModel
from tyframe.typed_df.base_typed_df import BaseTypedDf, JoinOn
from tyframe.typed_df.polars.common import PolarsJoinType, flip_bool
from tyframe.typed_df.polars.typed_polars import PolarsAggs

type TypedPlDataframeInputData = pl.LazyFrame | list[BaseDfModel]


class TypedLazyPolarsDataFrame[
    ModelType: BaseDfModel[Any],  # pyright:ignore[reportExplicitAny]
](BaseTypedDf[ModelType, pl.LazyFrame, PolarsJoinType, PolarsAggs], metaclass=ABCMeta):
    _df: pl.LazyFrame
    model: type[ModelType]

    @override
    def _select(self, columns: list[str]) -> pl.LazyFrame:
        return self._df.select(columns)

    @override
    def _head_record(self) -> dict[str, Any]:  # pyright:ignore[reportExplicitAny]
        return self._df.head(n=1).collect().to_dicts()[0]

    @override
    def _records(self) -> list[dict[str, Any]]:  # pyright:ignore[reportExplicitAny]
        return self._df.collect().to_dicts()

    @override
    def _count(self) -> int:
        return self._df.collect().height

    @override
    def _distinct_df(self) -> pl.LazyFrame:
        return self._df.unique(keep='first')

    @override
    def _union_df(self, other: pl.LazyFrame) -> pl.LazyFrame:
        return pl.concat(
            [self._df, other],
            rechunk=False,
            how='vertical',
        ).lazy()

    @override
    def _join_df(
        self,
        other: pl.LazyFrame,
        on: JoinOn,
        how: PolarsJoinType,
    ) -> pl.LazyFrame:
        polars_how: JoinStrategy = 'full' if how == 'outer' else how
        if isinstance(on, dict):
            return self._df.join(other, left_on=list(on.keys()), right_on=list(on.values()), how=polars_how)
        return self._df.join(other, on=on, how=polars_how)

    @override
    def _group_by_agg_df(
        self,
        by: str | list[str],
        aggs: PolarsAggs,
    ) -> pl.LazyFrame:
        return self._df.group_by(by).agg(aggs).sort(by)

    @override
    def filter(
        self,
        predicate_col: IntoExprColumn | Iterable[IntoExprColumn],
    ) -> Self:
        return self._pass_through(self._df.filter(predicate_col))

    def sort(
        self,
        by: IntoExpr | Iterable[IntoExpr],
        *,
        ascending: bool | list[bool] = True,
    ) -> Self:
        descending = flip_bool(ascending)
        return self._pass_through(
            self._df.sort(
                by,
                descending=descending,
            ),
        )
