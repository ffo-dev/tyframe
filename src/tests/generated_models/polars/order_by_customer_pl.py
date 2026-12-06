import polars as pl
from tests.test_classes.models import OrderByCustomer
from tyframe.tagging import TyframeTag
from tyframe.typed_df.polars.typed_polars import TypedPolarsDataFrame


#### CODE-GEN START
class OrderByCustomerPl(TypedPolarsDataFrame[OrderByCustomer]):
    model: type[OrderByCustomer] = OrderByCustomer
    id: str = 'id'
    order_id: str = 'order_id'
    amount: str = 'amount'

    @property
    def id_col(self) -> pl.Series:
        return self._df[self.id]

    @property
    def order_id_col(self) -> pl.Series:
        return self._df[self.order_id]

    @property
    def amount_col(self) -> pl.Series:
        return self._df[self.amount]

    @classmethod
    def columns_with_tag(cls, tag: TyframeTag) -> list[str]:
        return cls.model.columns_with_tag(tag)


#### CODE-GEN END
