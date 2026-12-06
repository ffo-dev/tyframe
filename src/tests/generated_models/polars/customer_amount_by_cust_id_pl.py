import polars as pl
from tests.test_classes.models import CustomerAmountByCustId
from tyframe.tagging import TyframeTag
from tyframe.typed_df.polars.typed_polars import TypedPolarsDataFrame


#### CODE-GEN START
class CustomerAmountByCustIdPl(TypedPolarsDataFrame[CustomerAmountByCustId]):
    model: type[CustomerAmountByCustId] = CustomerAmountByCustId
    customer_id: str = 'customer_id'
    amount: str = 'amount'

    @property
    def customer_id_col(self) -> pl.Series:
        return self._df[self.customer_id]

    @property
    def amount_col(self) -> pl.Series:
        return self._df[self.amount]

    @classmethod
    def columns_with_tag(cls, tag: TyframeTag) -> list[str]:
        return cls.model.columns_with_tag(tag)


#### CODE-GEN END
