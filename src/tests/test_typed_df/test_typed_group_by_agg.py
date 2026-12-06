import polars as pl

from tests.generated_models.lazy_polars.customer_spend_by_cust_id_lpl import CustomerSpendByCustIdLpl
from tests.generated_models.lazy_polars.order_lpl import OrderLpl
from tests.generated_models.pandas.customer_amount_by_cust_id_pd import CustomerAmountByCustIdPd
from tests.generated_models.pandas.order_pd import OrderPd
from tests.generated_models.polars.customer_pl import CustomerPl
from tests.generated_models.polars.customer_spend_by_cust_id_pl import CustomerSpendByCustIdPl
from tests.generated_models.polars.customer_spend_pl import CustomerSpendPl
from tests.generated_models.polars.order_pl import OrderPl
from tests.test_classes.models import Customer, CustomerAmountByCustId, CustomerSpendByCustId, Order
from tyframe.validation.pandas import PandasValidator
from tyframe.validation.polars import LazyPolarsValidator, PolarsValidator

CUSTOMERS = [
    Customer(id=1, name='Alice'),
    Customer(id=2, name='Bob'),
    Customer(id=3, name='Charlie'),
]
ORDERS = [
    Order(order_id=101, customer_id=1, amount=50.0),
    Order(order_id=102, customer_id=1, amount=75.0),
    Order(order_id=103, customer_id=2, amount=20.0),
]


def test_group_by_agg_polars() -> None:
    orders = OrderPl(input_data=ORDERS, validator=PolarsValidator())
    result = orders.group_by_agg(
        result_type=CustomerSpendByCustIdPl,
        validator=PolarsValidator(),
        by=OrderPl.customer_id,
        aggs=pl.col(OrderPl.amount).sum().alias(CustomerSpendByCustIdPl.total),
    )
    assert isinstance(result, CustomerSpendByCustIdPl)
    assert result.validated
    records = result.collect()
    assert len(records) == 2
    # result is sorted by the group key
    assert records == [
        CustomerSpendByCustId(customer_id=1, total=125.0),
        CustomerSpendByCustId(customer_id=2, total=20.0),
    ]


def test_group_by_agg_lazy_polars() -> None:
    orders = OrderLpl(input_data=ORDERS, validator=LazyPolarsValidator())
    result = orders.group_by_agg(
        result_type=CustomerSpendByCustIdLpl,
        validator=LazyPolarsValidator(),
        by=OrderLpl.customer_id,
        aggs=pl.col(OrderLpl.amount).sum().alias(CustomerSpendByCustIdLpl.total),
    )
    assert isinstance(result, CustomerSpendByCustIdLpl)
    assert result.validated
    records = result.collect()
    assert len(records) == 2
    assert records == [
        CustomerSpendByCustId(customer_id=1, total=125.0),
        CustomerSpendByCustId(customer_id=2, total=20.0),
    ]


def test_group_by_agg_pandas() -> None:
    orders = OrderPd(input_data=ORDERS, validator=PandasValidator())
    # pandas keeps both the group key name and the original agg column name
    result = orders.group_by_agg(
        result_type=CustomerAmountByCustIdPd,
        validator=PandasValidator(),
        by=OrderPd.customer_id,
        aggs={OrderPd.amount: 'sum'},  # 'sum' is a pandas func name, not a column
    )
    assert isinstance(result, CustomerAmountByCustIdPd)
    assert result.validated
    records = result.collect()
    assert len(records) == 2
    assert CustomerAmountByCustId(customer_id=1, amount=125.0) in records
    assert CustomerAmountByCustId(customer_id=2, amount=20.0) in records


def test_group_by_agg_list_by_polars() -> None:
    """Group by a list of columns (single-element list)."""
    customers = CustomerPl(input_data=CUSTOMERS, validator=PolarsValidator())
    result = customers.group_by_agg(
        result_type=CustomerSpendPl,
        validator=PolarsValidator(),
        by=[CustomerPl.id],
        aggs=pl.col(CustomerPl.id).count().alias(CustomerSpendPl.total),
    )
    records = result.collect()
    assert len(records) == 3
