from abc import ABCMeta, abstractmethod
from collections.abc import Iterable
from typing import Any, Protocol, Self, TypeGuard, TypeVar

from tyframe.base_df_model.base_df_model import BaseDfModel
from tyframe.validation.base_validator import BaseValidator
from tyframe.validation.exceptions.argument_exception import (
    InvalidInputTypesError,
    InvalidSkipValidationError,
)


class TypedDfProtocol(Protocol):
    @classmethod
    def columns(cls) -> list[str]: ...

    def __init__(
        self,
        input_data: Any,  # pyright:ignore[reportAny, reportExplicitAny]  # noqa: ANN401
        validator: BaseValidator[Any],  # pyright:ignore[reportExplicitAny]
        *,
        skip_validation: bool = False,
    ) -> None: ...


DataFrameType = TypeVar('DataFrameType')
JoinHowT = TypeVar('JoinHowT', bound=str)
AggsT = TypeVar('AggsT')
_T = TypeVar('_T', bound=TypedDfProtocol)

JoinOn = str | list[str] | dict[str, str]
"""Join key specification: same-name column(s), or a mapping of left→right column names."""


class BaseTypedDf[
    ModelType: BaseDfModel[Any],  # pyright:ignore[reportExplicitAny]
    DataFrameType,
    JoinHowT,
    AggsT,
](metaclass=ABCMeta):
    _df: DataFrameType
    validator: BaseValidator[DataFrameType]
    model: type[ModelType]
    validated: bool

    def __init__(
        self,
        input_data: DataFrameType | Iterable[ModelType],
        validator: BaseValidator[DataFrameType],
        *,
        skip_validation: bool = False,
    ) -> None:
        self.validator = validator
        if skip_validation:
            if self._is_dataframe_type(input_data):
                self._df = input_data
                self.validated = False
                return
            raise InvalidSkipValidationError(self.model)

        if self._is_dataframe_type(input_data):
            self._df = self.validator.validate(
                self.model,
                input_data,
            )
        elif self._is_model_iterable(input_data):
            self._df = self.validator.create_dataframe(
                input_data,
                self.model,
            )
        else:
            raise InvalidInputTypesError(
                type(input_data),
                [
                    self.model.__name__,
                    f'[{self.validator.df_type.__name__}]',
                ],
            )
        self.validated = True

    def _is_model_iterable(
        self,
        input_data: Any,  # pyright:ignore[reportAny, reportExplicitAny]  # noqa: ANN401
    ) -> TypeGuard[Iterable[ModelType]]:
        return isinstance(input_data, Iterable) and all(isinstance(el, self.model) for el in input_data)  # pyright:ignore[reportUnknownVariableType]

    def _is_dataframe_type(
        self,
        input_data: Any,  # pyright:ignore[reportAny, reportExplicitAny]  # noqa: ANN401
    ) -> TypeGuard[DataFrameType]:
        return isinstance(input_data, self.validator.df_type)

    @property
    def df(self) -> DataFrameType:
        return self._df  # pragma: no cover

    @classmethod
    def columns(cls) -> list[str]:
        return list(cls.model.columns)

    def select(
        self,
        columns: list[str],
    ) -> DataFrameType:
        return self._select(columns)

    def select_to(
        self,
        to_type: type[_T],
    ) -> _T:
        return to_type(
            self.select(to_type.columns()),
            self.validator,
            skip_validation=True,
        )

    @abstractmethod
    def filter(self, *args: Any, **kwargs: Any) -> Self:  # pyright:ignore[reportExplicitAny, reportAny]
        raise NotImplementedError  # pragma: no cover

    @abstractmethod
    def _select(self, columns: list[str]) -> DataFrameType:
        raise NotImplementedError  # pragma: no cover

    @abstractmethod
    def _head_record(self) -> dict[str, Any]:  # pyright:ignore[reportExplicitAny]
        raise NotImplementedError  # pragma: no cover

    @abstractmethod
    def _records(self) -> Iterable[dict[str, Any]]:  # pyright:ignore[reportExplicitAny]
        raise NotImplementedError  # pragma: no cover

    @abstractmethod
    def _count(self) -> int:
        raise NotImplementedError  # pragma: no cover

    @abstractmethod
    def _distinct_df(self) -> DataFrameType:
        raise NotImplementedError  # pragma: no cover

    @abstractmethod
    def _union_df(self, other: DataFrameType) -> DataFrameType:
        raise NotImplementedError  # pragma: no cover

    @abstractmethod
    def _join_df(
        self,
        other: DataFrameType,
        on: JoinOn,
        how: JoinHowT,
    ) -> DataFrameType:
        raise NotImplementedError  # pragma: no cover

    @abstractmethod
    def _group_by_agg_df(
        self,
        by: str | list[str],
        aggs: AggsT,
    ) -> DataFrameType:
        raise NotImplementedError  # pragma: no cover

    def join(
        self,
        other: 'BaseTypedDf[Any, DataFrameType, JoinHowT, AggsT]',  # pyright:ignore[reportExplicitAny]
        result_type: type[_T],
        validator: BaseValidator[DataFrameType],
        on: JoinOn,
        how: JoinHowT = 'inner',  # type: ignore[assignment]
    ) -> _T:
        """Join this typed DataFrame with another and return a new typed wrapper.

        Args:
            other: The other typed DataFrame to join with.
            result_type: The typed wrapper class for the joined result. Its model must
                cover all columns from both sides (minus the right-side join key for
                non-cross joins).
            validator: Validator used to validate the joined DataFrame against
                ``result_type``'s model.
            on: Join key(s). A string or list of strings for same-name columns on both
                sides, or a dict mapping left column names to right column names.
            how: Join strategy. Supported values depend on the backend.

        Returns:
            A new instance of ``result_type`` wrapping the joined DataFrame.
        """
        joined = self._join_df(other._df, on, how)  # pyright:ignore[reportPrivateUsage]  # noqa: SLF001
        return result_type(joined, validator)

    def group_by_agg(
        self,
        result_type: type[_T],
        validator: BaseValidator[DataFrameType],
        by: str | list[str],
        aggs: AggsT,
    ) -> _T:
        """Group by column(s) and aggregate, returning a new typed wrapper.

        Args:
            result_type: The typed wrapper class for the aggregated result. Its model
                must cover the group-by column(s) plus all aggregated output columns.
            validator: Validator used to validate the result against ``result_type``'s model.
            by: Column name(s) to group by.
            aggs: Aggregation specification. The type depends on the backend.

        Returns:
            A new instance of ``result_type`` wrapping the aggregated DataFrame.
        """
        aggregated = self._group_by_agg_df(by, aggs)
        return result_type(aggregated, validator)

    def first(self) -> ModelType:
        return self.model(**self._head_record())

    def collect(self) -> list[ModelType]:
        return [self.model(**row) for row in self._records()]

    def count(self) -> int:
        return self._count()

    ## SafeOps, which return a new instance of the same type,
    # with the same validator, and skip validation since the schema is guaranteed to be
    # the same.

    def _pass_through(self, df: DataFrameType) -> Self:
        return type(self)(
            df,
            self.validator,
            skip_validation=True,
        )

    def distinct(self) -> Self:
        return self._pass_through(self._distinct_df())

    def union(self, other: Self) -> Self:
        return self._pass_through(self._union_df(other._df))
