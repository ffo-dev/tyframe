import pandas as pd
from tests.test_classes.models import CustomerSpendByCustId
from tyframe.tagging import TyframeTag
from tyframe.typed_df.pandas.typed_pandas import TypedPandasDataFrame


#### CODE-GEN START
class CustomerSpendByCustIdPd(TypedPandasDataFrame[CustomerSpendByCustId]):
    model: type[CustomerSpendByCustId] = CustomerSpendByCustId
    customer_id: str = 'customer_id'
    total: str = 'total'

    @property
    def customer_id_col(self) -> pd.Series:
        return self._df[self.customer_id]

    @property
    def total_col(self) -> pd.Series:
        return self._df[self.total]

    @classmethod
    def columns_with_tag(cls, tag: TyframeTag) -> list[str]:
        return cls.model.columns_with_tag(tag)


#### CODE-GEN END
