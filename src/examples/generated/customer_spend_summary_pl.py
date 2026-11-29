import polars as pl

from examples.custom.csv_polars_base import CsvPolarsDataFrame
from examples.source.reports import CustomerSpendSummary
from tyframe.tagging import TyframeTag


#### CODE-GEN START
class CustomerSpendSummaryPl(CsvPolarsDataFrame[CustomerSpendSummary]):
    model: type[CustomerSpendSummary] = CustomerSpendSummary
    id: str = 'id'
    name: str = 'name'
    last_name: str = 'last_name'
    net_spend: str = 'net_spend'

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
    def net_spend_col(self) -> pl.Series:
        return self._df[self.net_spend]

    @classmethod
    def columns_with_tag(cls, tag: TyframeTag) -> list[str]:
        return cls.model.columns_with_tag(tag)


#### CODE-GEN END
