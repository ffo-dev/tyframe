import polars as pl
from tests.test_classes.models import CustomerOrder
from tyframe.tagging import TyframeTag
from tyframe.typed_df.polars.typed_polars import TypedPolarsDataFrame


#### CODE-GEN START
class CustomerOrderPl(TypedPolarsDataFrame[CustomerOrder]):
    model: type[CustomerOrder] = CustomerOrder
    id: str = 'id'
    name: str = 'name'
    order_id: str = 'order_id'
    amount: str = 'amount'

    @property
    def id_col(self) -> pl.Series:
        return self._df[self.id]

    @property
    def name_col(self) -> pl.Series:
        return self._df[self.name]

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
