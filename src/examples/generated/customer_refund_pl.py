import polars as pl

from examples.custom.csv_polars_base import CsvPolarsDataFrame
from examples.source.reports import CustomerRefund
from tyframe.tagging import TyframeTag


#### CODE-GEN START
class CustomerRefundPl(CsvPolarsDataFrame[CustomerRefund]):
    model: type[CustomerRefund] = CustomerRefund
    customer_id: str = 'customer_id'
    refunded: str = 'refunded'

    @property
    def customer_id_col(self) -> pl.Series:
        return self._df[self.customer_id]

    @property
    def refunded_col(self) -> pl.Series:
        return self._df[self.refunded]

    @classmethod
    def columns_with_tag(cls, tag: TyframeTag) -> list[str]:
        return cls.model.columns_with_tag(tag)


#### CODE-GEN END
