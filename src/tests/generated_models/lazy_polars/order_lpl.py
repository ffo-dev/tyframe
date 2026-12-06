import polars as pl

from tests.test_classes.models import Order
from tyframe.tagging import TyframeTag
from tyframe.typed_df.polars.typed_lazy_polars import TypedLazyPolarsDataFrame


#### CODE-GEN START
class OrderLpl(TypedLazyPolarsDataFrame[Order]):
    model: type[Order] = Order
    order_id: str = 'order_id'
    customer_id: str = 'customer_id'
    amount: str = 'amount'

    @property
    def order_id_col(self) -> pl.Series:
        return self._df.select(self.order_id).collect().to_series()

    @property
    def customer_id_col(self) -> pl.Series:
        return self._df.select(self.customer_id).collect().to_series()

    @property
    def amount_col(self) -> pl.Series:
        return self._df.select(self.amount).collect().to_series()

    @classmethod
    def columns_with_tag(cls, tag: TyframeTag) -> list[str]:
        return cls.model.columns_with_tag(tag)


#### CODE-GEN END
