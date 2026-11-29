import polars as pl

from examples.custom.csv_polars_base import CsvPolarsDataFrame
from examples.source.reports import RevenueByRegion
from tyframe.tagging import TyframeTag


#### CODE-GEN START
class RevenueByRegionPl(CsvPolarsDataFrame[RevenueByRegion]):
    model: type[RevenueByRegion] = RevenueByRegion
    region: str = 'region'
    revenue: str = 'revenue'

    @property
    def region_col(self) -> pl.Series:
        return self._df[self.region]

    @property
    def revenue_col(self) -> pl.Series:
        return self._df[self.revenue]

    @classmethod
    def columns_with_tag(cls, tag: TyframeTag) -> list[str]:
        return cls.model.columns_with_tag(tag)


#### CODE-GEN END
