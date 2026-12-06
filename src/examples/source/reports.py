from tyframe.base_df_model import BaseDfModel


class RevenueByRegion(BaseDfModel):
    region: str
    revenue: float


class CustomerSpend(BaseDfModel):
    """Aggregated gross spend per customer (before refunds)."""

    customer_id: int
    spent: float


class CustomerRefund(BaseDfModel):
    """Aggregated refunds per customer."""

    customer_id: int
    refunded: float


class SpendAndRefund(BaseDfModel):
    """Joined spend + refund per customer."""

    customer_id: int
    spent: float
    refunded: float


class CustomerSpendDetail(BaseDfModel):
    """Customer joined with spend + refund (polars join drops the right key)."""

    id: int
    name: str
    last_name: str
    spent: float
    refunded: float


class CustomerSpendSummary(BaseDfModel):
    id: int
    name: str
    last_name: str
    net_spend: float
