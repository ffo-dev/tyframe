import polars as pl

from examples.custom.csv_polars_base import CsvPolarsDataFrame
from examples.source.reports import CustomerSpend
from tyframe.tagging import TyframeTag


#### CODE-GEN START
class CustomerSpendPl(CsvPolarsDataFrame[CustomerSpend]):
    model: type[CustomerSpend] = CustomerSpend
    customer_id: str = 'customer_id'
    spent: str = 'spent'

    @property
    def customer_id_col(self) -> pl.Series:
        return self._df[self.customer_id]

    @property
    def spent_col(self) -> pl.Series:
        return self._df[self.spent]

    @classmethod
    def columns_with_tag(cls, tag: TyframeTag) -> list[str]:
        return cls.model.columns_with_tag(tag)


#### CODE-GEN END
