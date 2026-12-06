import pandas as pd
from tests.test_classes.models import CustomerAmountByCustId
from tyframe.tagging import TyframeTag
from tyframe.typed_df.pandas.typed_pandas import TypedPandasDataFrame


#### CODE-GEN START
class CustomerAmountByCustIdPd(TypedPandasDataFrame[CustomerAmountByCustId]):
    model: type[CustomerAmountByCustId] = CustomerAmountByCustId
    customer_id: str = 'customer_id'
    amount: str = 'amount'

    @property
    def customer_id_col(self) -> pd.Series:
        return self._df[self.customer_id]

    @property
    def amount_col(self) -> pd.Series:
        return self._df[self.amount]

    @classmethod
    def columns_with_tag(cls, tag: TyframeTag) -> list[str]:
        return cls.model.columns_with_tag(tag)


#### CODE-GEN END
