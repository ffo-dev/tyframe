import polars as pl

from tests.test_classes.models import CustomerSpend
from tyframe.tagging import TyframeTag
from tyframe.typed_df.polars.typed_lazy_polars import TypedLazyPolarsDataFrame


#### CODE-GEN START
class CustomerSpendLpl(TypedLazyPolarsDataFrame[CustomerSpend]):
    model: type[CustomerSpend] = CustomerSpend
    id: str = 'id'
    total: str = 'total'

    @property
    def id_col(self) -> pl.Series:
        return self._df.select(self.id).collect().to_series()

    @property
    def total_col(self) -> pl.Series:
        return self._df.select(self.total).collect().to_series()

    @classmethod
    def columns_with_tag(cls, tag: TyframeTag) -> list[str]:
        return cls.model.columns_with_tag(tag)


#### CODE-GEN END
