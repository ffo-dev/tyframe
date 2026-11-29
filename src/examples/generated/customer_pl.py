import polars as pl

from examples.custom.csv_polars_base import CsvPolarsDataFrame
from examples.source.models import Customer
from tyframe.tagging import TyframeTag


#### CODE-GEN START
class CustomerPl(CsvPolarsDataFrame[Customer]):
    model: type[Customer] = Customer
    id: str = 'id'
    name: str = 'name'
    last_name: str = 'last_name'

    @property
    def id_col(self) -> pl.Series:
        return self._df[self.id]

    @property
    def name_col(self) -> pl.Series:
        return self._df[self.name]

    @property
    def last_name_col(self) -> pl.Series:
        return self._df[self.last_name]

    @classmethod
    def columns_with_tag(cls, tag: TyframeTag) -> list[str]:
        return cls.model.columns_with_tag(tag)


#### CODE-GEN END
