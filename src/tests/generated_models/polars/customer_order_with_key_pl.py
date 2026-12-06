import polars as pl
from tests.test_classes.models import CustomerOrderWithKey
from tyframe.tagging import TyframeTag
from tyframe.typed_df.polars.typed_polars import TypedPolarsDataFrame


#### CODE-GEN START
class CustomerOrderWithKeyPl(TypedPolarsDataFrame[CustomerOrderWithKey]):
    model: type[CustomerOrderWithKey] = CustomerOrderWithKey
    id: str = 'id'
    name: str = 'name'
    customer_id: str = 'customer_id'
    order_id: str = 'order_id'
    amount: str = 'amount'

    @property
    def id_col(self) -> pl.Series:
        return self._df[self.id]

    @property
    def name_col(self) -> pl.Series:
        return self._df[self.name]

    @property
    def customer_id_col(self) -> pl.Series:
        return self._df[self.customer_id]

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
