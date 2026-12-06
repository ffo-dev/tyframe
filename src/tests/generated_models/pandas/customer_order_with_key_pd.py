import pandas as pd
from tests.test_classes.models import CustomerOrderWithKey
from tyframe.tagging import TyframeTag
from tyframe.typed_df.pandas.typed_pandas import TypedPandasDataFrame


#### CODE-GEN START
class CustomerOrderWithKeyPd(TypedPandasDataFrame[CustomerOrderWithKey]):
    model: type[CustomerOrderWithKey] = CustomerOrderWithKey
    id: str = 'id'
    name: str = 'name'
    customer_id: str = 'customer_id'
    order_id: str = 'order_id'
    amount: str = 'amount'

    @property
    def id_col(self) -> pd.Series:
        return self._df[self.id]

    @property
    def name_col(self) -> pd.Series:
        return self._df[self.name]

    @property
    def customer_id_col(self) -> pd.Series:
        return self._df[self.customer_id]

    @property
    def order_id_col(self) -> pd.Series:
        return self._df[self.order_id]

    @property
    def amount_col(self) -> pd.Series:
        return self._df[self.amount]

    @classmethod
    def columns_with_tag(cls, tag: TyframeTag) -> list[str]:
        return cls.model.columns_with_tag(tag)


#### CODE-GEN END
