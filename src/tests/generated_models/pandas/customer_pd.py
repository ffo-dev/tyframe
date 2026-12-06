import pandas as pd
from tests.test_classes.models import Customer
from tyframe.tagging import TyframeTag
from tyframe.typed_df.pandas.typed_pandas import TypedPandasDataFrame


#### CODE-GEN START
class CustomerPd(TypedPandasDataFrame[Customer]):
    model: type[Customer] = Customer
    id: str = 'id'
    name: str = 'name'

    @property
    def id_col(self) -> pd.Series:
        return self._df[self.id]

    @property
    def name_col(self) -> pd.Series:
        return self._df[self.name]

    @classmethod
    def columns_with_tag(cls, tag: TyframeTag) -> list[str]:
        return cls.model.columns_with_tag(tag)


#### CODE-GEN END
