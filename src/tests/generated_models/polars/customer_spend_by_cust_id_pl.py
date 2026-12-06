import polars as pl
from tests.test_classes.models import CustomerSpendByCustId
from tyframe.tagging import TyframeTag
from tyframe.typed_df.polars.typed_polars import TypedPolarsDataFrame


#### CODE-GEN START
class CustomerSpendByCustIdPl(TypedPolarsDataFrame[CustomerSpendByCustId]):
    model: type[CustomerSpendByCustId] = CustomerSpendByCustId
    customer_id: str = 'customer_id'
    total: str = 'total'

    @property
    def customer_id_col(self) -> pl.Series:
        return self._df[self.customer_id]

    @property
    def total_col(self) -> pl.Series:
        return self._df[self.total]

    @classmethod
    def columns_with_tag(cls, tag: TyframeTag) -> list[str]:
        return cls.model.columns_with_tag(tag)


#### CODE-GEN END
