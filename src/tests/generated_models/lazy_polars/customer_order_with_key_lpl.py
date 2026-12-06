import polars as pl

from tests.test_classes.models import CustomerOrderWithKey
from tyframe.tagging import TyframeTag
from tyframe.typed_df.polars.typed_lazy_polars import TypedLazyPolarsDataFrame


#### CODE-GEN START
class CustomerOrderWithKeyLpl(TypedLazyPolarsDataFrame[CustomerOrderWithKey]):
    model: type[CustomerOrderWithKey] = CustomerOrderWithKey
    id: str = 'id'
    name: str = 'name'
    customer_id: str = 'customer_id'
    order_id: str = 'order_id'
    amount: str = 'amount'

    @property
    def id_col(self) -> pl.Series:
        return self._df.select(self.id).collect().to_series()

    @property
    def name_col(self) -> pl.Series:
        return self._df.select(self.name).collect().to_series()

    @property
    def customer_id_col(self) -> pl.Series:
        return self._df.select(self.customer_id).collect().to_series()

    @property
    def order_id_col(self) -> pl.Series:
        return self._df.select(self.order_id).collect().to_series()

    @property
    def amount_col(self) -> pl.Series:
        return self._df.select(self.amount).collect().to_series()

    @classmethod
    def columns_with_tag(cls, tag: TyframeTag) -> list[str]:
        return cls.model.columns_with_tag(tag)


#### CODE-GEN END
