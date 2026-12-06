import polars as pl

from examples.custom.csv_polars_base import CsvPolarsDataFrame
from examples.source.reports import CustomerSpendDetail
from tyframe.tagging import TyframeTag


#### CODE-GEN START
class CustomerSpendDetailPl(CsvPolarsDataFrame[CustomerSpendDetail]):
    model: type[CustomerSpendDetail] = CustomerSpendDetail
    id: str = 'id'
    name: str = 'name'
    last_name: str = 'last_name'
    spent: str = 'spent'
    refunded: str = 'refunded'

    @property
    def id_col(self) -> pl.Series:
        return self._df[self.id]

    @property
    def name_col(self) -> pl.Series:
        return self._df[self.name]

    @property
    def last_name_col(self) -> pl.Series:
        return self._df[self.last_name]

    @property
    def spent_col(self) -> pl.Series:
        return self._df[self.spent]

    @property
    def refunded_col(self) -> pl.Series:
        return self._df[self.refunded]

    @classmethod
    def columns_with_tag(cls, tag: TyframeTag) -> list[str]:
        return cls.model.columns_with_tag(tag)


#### CODE-GEN END
