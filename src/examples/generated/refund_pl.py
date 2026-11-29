import polars as pl

from examples.custom.csv_polars_base import CsvPolarsDataFrame
from examples.source.models import Refund
from tyframe.tagging import TyframeTag


#### CODE-GEN START
class RefundPl(CsvPolarsDataFrame[Refund]):
    model: type[Refund] = Refund
    id: str = 'id'
    customer_id: str = 'customer_id'
    amount: str = 'amount'
    reason: str = 'reason'

    @property
    def id_col(self) -> pl.Series:
        return self._df[self.id]

    @property
    def customer_id_col(self) -> pl.Series:
        return self._df[self.customer_id]

    @property
    def amount_col(self) -> pl.Series:
        return self._df[self.amount]

    @property
    def reason_col(self) -> pl.Series:
        return self._df[self.reason]

    @classmethod
    def columns_with_tag(cls, tag: TyframeTag) -> list[str]:
        return cls.model.columns_with_tag(tag)


#### CODE-GEN END
