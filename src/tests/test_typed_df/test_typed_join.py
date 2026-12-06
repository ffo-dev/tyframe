from tests.generated_models.lazy_polars.customer_lpl import CustomerLpl
from tests.generated_models.lazy_polars.customer_order_lpl import CustomerOrderLpl
from tests.generated_models.lazy_polars.order_by_customer_lpl import OrderByCustomerLpl
from tests.generated_models.lazy_polars.order_lpl import OrderLpl
from tests.generated_models.pandas.customer_order_pd import CustomerOrderPd
from tests.generated_models.pandas.customer_order_with_key_pd import CustomerOrderWithKeyPd
from tests.generated_models.pandas.customer_pd import CustomerPd
from tests.generated_models.pandas.order_by_customer_pd import OrderByCustomerPd
from tests.generated_models.pandas.order_pd import OrderPd
from tests.generated_models.polars.customer_order_pl import CustomerOrderPl
from tests.generated_models.polars.customer_pl import CustomerPl
from tests.generated_models.polars.order_by_customer_pl import OrderByCustomerPl
from tests.generated_models.polars.order_pl import OrderPl
from tests.test_classes.models import Customer, CustomerOrder, CustomerOrderWithKey, Order, OrderByCustomer
from tyframe.validation.pandas import PandasValidator
from tyframe.validation.polars import LazyPolarsValidator, PolarsValidator

CUSTOMERS = [
    Customer(id=1, name='Alice'),
    Customer(id=2, name='Bob'),
    Customer(id=3, name='Charlie'),
]
ORDERS = [
    OrderByCustomer(id=1, order_id=101, amount=50.0),
    OrderByCustomer(id=1, order_id=102, amount=75.0),
    OrderByCustomer(id=2, order_id=103, amount=20.0),
]
ORDERS_DIFF_KEY = [
    Order(order_id=101, customer_id=1, amount=50.0),
    Order(order_id=103, customer_id=2, amount=20.0),
]


def test_join_inner_polars() -> None:
    customers = CustomerPl(input_data=CUSTOMERS, validator=PolarsValidator())
    orders = OrderByCustomerPl(input_data=ORDERS, validator=PolarsValidator())
    joined = customers.join(
        orders, result_type=CustomerOrderPl, validator=PolarsValidator(), on=CustomerPl.id, how='inner'
    )
    assert isinstance(joined, CustomerOrderPl)
    assert joined.validated
    records = joined.collect()
    assert len(records) == 3
    assert CustomerOrder(id=1, name='Alice', order_id=101, amount=50.0) in records
    assert CustomerOrder(id=1, name='Alice', order_id=102, amount=75.0) in records
    assert CustomerOrder(id=2, name='Bob', order_id=103, amount=20.0) in records


def test_join_left_polars() -> None:
    customers = CustomerPl(input_data=CUSTOMERS, validator=PolarsValidator())
    orders = OrderByCustomerPl(input_data=ORDERS[:1], validator=PolarsValidator())
    joined = customers.join(
        orders, result_type=CustomerOrderPl, validator=PolarsValidator(), on=CustomerPl.id, how='left'
    )
    # 3 customers, only id=1 matches → 3 rows (2 with null order columns)
    assert joined.count() == 3


def test_join_inner_pandas() -> None:
    customers = CustomerPd(input_data=CUSTOMERS, validator=PandasValidator())
    orders = OrderByCustomerPd(input_data=ORDERS, validator=PandasValidator())
    joined = customers.join(
        orders, result_type=CustomerOrderPd, validator=PandasValidator(), on=CustomerPd.id, how='inner'
    )
    assert isinstance(joined, CustomerOrderPd)
    assert joined.validated
    records = joined.collect()
    assert len(records) == 3
    assert CustomerOrder(id=1, name='Alice', order_id=101, amount=50.0) in records


def test_join_left_pandas() -> None:
    customers = CustomerPd(input_data=CUSTOMERS, validator=PandasValidator())
    orders = OrderByCustomerPd(input_data=ORDERS, validator=PandasValidator())
    joined = customers.join(
        orders, result_type=CustomerOrderPd, validator=PandasValidator(), on=CustomerPd.id, how='left'
    )
    # Customer 1 matches 2 orders, customer 2 matches 1, customer 3 matches 0 → 4 rows
    assert joined.count() == 4


def test_join_inner_lazy_polars() -> None:
    customers = CustomerLpl(input_data=CUSTOMERS, validator=LazyPolarsValidator())
    orders = OrderByCustomerLpl(input_data=ORDERS, validator=LazyPolarsValidator())
    joined = customers.join(
        orders, result_type=CustomerOrderLpl, validator=LazyPolarsValidator(), on=CustomerLpl.id, how='inner'
    )
    assert isinstance(joined, CustomerOrderLpl)
    assert joined.validated
    records = joined.collect()
    assert len(records) == 3
    assert CustomerOrder(id=1, name='Alice', order_id=101, amount=50.0) in records


def test_join_result_is_typed() -> None:
    """The result of join returns the correct typed wrapper, not the input type."""
    customers = CustomerPl(input_data=CUSTOMERS, validator=PolarsValidator())
    orders = OrderByCustomerPl(input_data=ORDERS, validator=PolarsValidator())
    joined = customers.join(
        orders, result_type=CustomerOrderPl, validator=PolarsValidator(), on=CustomerPl.id, how='inner'
    )
    assert type(joined) is CustomerOrderPl
    assert not isinstance(joined, CustomerPl)


def test_join_dict_on_polars() -> None:
    """Join with different column names on left/right via dict."""
    customers = CustomerPl(input_data=CUSTOMERS, validator=PolarsValidator())
    orders = OrderPl(input_data=ORDERS_DIFF_KEY, validator=PolarsValidator())
    # polars drops the right join key, so result has id, name, order_id, amount
    joined = customers.join(
        orders,
        result_type=CustomerOrderPl,
        validator=PolarsValidator(),
        on={CustomerPl.id: OrderPl.customer_id},
        how='inner',
    )
    assert isinstance(joined, CustomerOrderPl)
    records = joined.collect()
    assert len(records) == 2
    assert CustomerOrder(id=1, name='Alice', order_id=101, amount=50.0) in records
    assert CustomerOrder(id=2, name='Bob', order_id=103, amount=20.0) in records


def test_join_dict_on_pandas() -> None:
    """Join with different column names on left/right via dict (pandas keeps right key)."""
    customers = CustomerPd(input_data=CUSTOMERS, validator=PandasValidator())
    orders = OrderPd(input_data=ORDERS_DIFF_KEY, validator=PandasValidator())
    joined = customers.join(
        orders,
        result_type=CustomerOrderWithKeyPd,
        validator=PandasValidator(),
        on={CustomerPd.id: OrderPd.customer_id},
        how='inner',
    )
    assert isinstance(joined, CustomerOrderWithKeyPd)
    records = joined.collect()
    assert len(records) == 2
    assert CustomerOrderWithKey(id=1, name='Alice', customer_id=1, order_id=101, amount=50.0) in records


def test_join_dict_on_lazy_polars() -> None:
    customers = CustomerLpl(input_data=CUSTOMERS, validator=LazyPolarsValidator())
    orders = OrderLpl(input_data=ORDERS_DIFF_KEY, validator=LazyPolarsValidator())
    joined = customers.join(
        orders,
        result_type=CustomerOrderLpl,
        validator=LazyPolarsValidator(),
        on={CustomerLpl.id: OrderLpl.customer_id},
        how='inner',
    )
    assert isinstance(joined, CustomerOrderLpl)
    records = joined.collect()
    assert len(records) == 2
    assert CustomerOrder(id=1, name='Alice', order_id=101, amount=50.0) in records
