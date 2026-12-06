import polars as pl

from tests.test_classes.models import OrderByCustomer
from tyframe.tagging import TyframeTag
from tyframe.typed_df.polars.typed_lazy_polars import TypedLazyPolarsDataFrame


#### CODE-GEN START
class OrderByCustomerLpl(TypedLazyPolarsDataFrame[OrderByCustomer]):
    model: type[OrderByCustomer] = OrderByCustomer
    id: str = 'id'
    order_id: str = 'order_id'
    amount: str = 'amount'

    @property
    def id_col(self) -> pl.Series:
        return self._df.select(self.id).collect().to_series()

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
