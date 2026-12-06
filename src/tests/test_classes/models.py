from typing import Annotated, Literal

from tyframe.base_df_model import BaseDfModel
from tyframe.tagging import BaseColumnTags, TyframeColumnTags, TyframeTag


class OneColModel(BaseDfModel):
    a: int


class TwoColModel(OneColModel):
    b: str


class OtherExample(BaseDfModel):
    yaba: str


class TaggedModel(BaseDfModel):
    id: Annotated[int, TyframeColumnTags('map_key')]
    price: Annotated[float, TyframeColumnTags(['unit_price', 'total_price'])]
    country: Annotated[str, TyframeColumnTags('country')]
    name: str


MyTag = TyframeTag | Literal['custom']


class CustomColumnTags(BaseColumnTags[MyTag]):
    pass


class CustomTagModel(BaseDfModel[MyTag]):
    a: Annotated[int, CustomColumnTags('custom')]
    b: Annotated[str, CustomColumnTags('map_key')]
    c: str


class Customer(BaseDfModel):
    id: int
    name: str


class OrderByCustomer(BaseDfModel):
    """Order model that shares the 'id' join key with Customer."""

    id: int
    order_id: int
    amount: float


class CustomerOrder(BaseDfModel):
    id: int
    name: str
    order_id: int
    amount: float


class Order(BaseDfModel):
    """Order with a differently-named join key (customer_id vs Customer.id)."""

    order_id: int
    customer_id: int
    amount: float


class CustomerOrderWithKey(BaseDfModel):
    """Joined result for pandas dict-join (pandas keeps the right join key)."""

    id: int
    name: str
    customer_id: int
    order_id: int
    amount: float


class CustomerSpend(BaseDfModel):
    """Aggregated result: sum of amounts per customer."""

    id: int
    total: float


class CustomerSpendByCustId(BaseDfModel):
    """Polars agg result: group key customer_id + aliased agg column."""

    customer_id: int
    total: float


class CustomerAmountByCustId(BaseDfModel):
    """Pandas agg result: group key customer_id + original column name amount."""

    customer_id: int
    amount: float
