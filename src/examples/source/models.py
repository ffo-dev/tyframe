from typing import Annotated

from tyframe.base_df_model import BaseDfModel
from tyframe.tagging import TyframeColumnConfig


class Customer(BaseDfModel):
    id: Annotated[int, TyframeColumnConfig(pk=True)]
    name: str
    last_name: str


class Transaction(BaseDfModel):
    customer_id: int
    amount: float
    region: str


class Refund(BaseDfModel):
    id: Annotated[int, TyframeColumnConfig(pk=True)]
    customer_id: int
    amount: float
    reason: str
