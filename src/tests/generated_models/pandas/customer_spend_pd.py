import pandas as pd
from tests.test_classes.models import CustomerSpend
from tyframe.tagging import TyframeTag
from tyframe.typed_df.pandas.typed_pandas import TypedPandasDataFrame


#### CODE-GEN START
class CustomerSpendPd(TypedPandasDataFrame[CustomerSpend]):
    model: type[CustomerSpend] = CustomerSpend
    id: str = 'id'
    total: str = 'total'

    @property
    def id_col(self) -> pd.Series:
        return self._df[self.id]

    @property
    def total_col(self) -> pd.Series:
        return self._df[self.total]

    @classmethod
    def columns_with_tag(cls, tag: TyframeTag) -> list[str]:
        return cls.model.columns_with_tag(tag)


#### CODE-GEN END
