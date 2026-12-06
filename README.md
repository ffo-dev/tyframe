# Tyframe

Tyframe generates typed pandas/polars DataFrame wrappers from your Python classes.

## Installation

```bash
pip install tyframe
```

## Usage

```bash
tyframe generate-typed-wrapper --input-path <source_dir> --output-path <output_dir> --df-type <df_type> --class-suffix <suffix> [--config-path <config.yml>]
```

Run `tyframe generate-typed-wrapper --help` for the full option list. If you omit a required option, the CLI prompts for it interactively (invalid answers, e.g. an unknown `--df-type` or a nonexistent `--input-path`, are re-prompted).

| Option | Required | Default | Description |
| --- | --- | --- | --- |
| `--input-path` | yes | — | Python file or directory with the `BaseDfModel` subclasses to wrap. |
| `--output-path` | yes | — | Directory the generated wrapper files are written to. |
| `--config-path` | no | `tyframe_config.yaml` | Generator config file (YAML or JSON): indentation size, column property suffix. |
| `--df-type` | yes | — | DataFrame library: `pandas`, `polars`, or `lazy_polars`. |
| `--class-suffix` | yes | — | Suffix appended to each model name, e.g. `Pl` -> `TransactionPl`. |

Example:

```bash
tyframe generate-typed-wrapper --input-path src/classes --output-path src/generated --config-path tyframe_config.yml --df-type pandas --class-suffix Pd
```

## Generation example

Input — a plain model:

```python
from tyframe.base_df_model import BaseDfModel


class Transaction(BaseDfModel):
    customer_id: int
    amount: float
    region: str
```

Generate the wrapper:

```bash
tyframe generate-typed-wrapper --input-path src/models --output-path src/generated --config-path tyframe_config.yml --df-type polars --class-suffix Pl
```

Output — a typed wrapper with the model bound as its signature:

```python
import polars as pl

from models import Transaction
from tyframe.tagging import TyframeTag
from tyframe.typed_df.polars.typed_polars import TypedPolarsDataFrame


#### CODE-GEN START
class TransactionPl(TypedPolarsDataFrame[Transaction]):
    model: type[Transaction] = Transaction
    customer_id: str = 'customer_id'
    amount: str = 'amount'
    region: str = 'region'

    @property
    def customer_id_col(self) -> pl.Series:
        return self._df[self.customer_id]

    @property
    def amount_col(self) -> pl.Series:
        return self._df[self.amount]

    @property
    def region_col(self) -> pl.Series:
        return self._df[self.region]

    @classmethod
    def columns_with_tag(cls, tag: TyframeTag) -> list[str]:
        return cls.model.columns_with_tag(tag)

    #### CODE-GEN END

    def big_transactions(self, min_amount: float) -> Self:
        """Filter and sort; wrapper operations return the same typed wrapper, so calls chain."""
        filtered = self.filter(pl.col(self.amount) > min_amount)
        return filtered.sort(self.amount, ascending=False)
```

## Typed operations: join and group_by_agg

Typed wrappers support composable operations that return new typed wrappers — `join` and `group_by_agg` each take a `result_type` (the wrapper class for the output schema) and a `validator`, and validate the result against that model:

```python
import polars as pl

from generated import CustomerOrderPl, CustomerPl, CustomerSpendPl, OrderPl
from tyframe.validation.polars import PolarsValidator

validator = PolarsValidator()

# group_by + agg → typed result
spend = transactions.group_by_agg(
    result_type=CustomerSpendPl,
    validator=validator,
    by=TransactionPl.customer_id,
    aggs=pl.col(TransactionPl.amount).sum().alias(CustomerSpendPl.total),
)

# join on same-name column
joined = customers.join(
    orders,
    result_type=CustomerOrderPl,
    validator=validator,
    on=CustomerPl.id,
    how='inner',
)

# join with different column names on each side
joined = customers.join(
    orders,
    result_type=CustomerOrderPl,
    validator=validator,
    on={CustomerPl.id: OrderPl.customer_id},
    how='left',
)
```

`on` accepts a `str`, `list[str]` (same-name columns on both sides), or `dict[str, str]` (left→right column mapping for differently-named keys). `how` is backend-specific: polars supports `'inner'`, `'left'`, `'right'`, `'outer'`, `'semi'`, `'anti'`, `'cross'`; pandas supports `'inner'`, `'left'`, `'right'`, `'outer'`. The `aggs` argument uses the backend's native expression types — polars expressions for polars/lazy_polars, a pandas agg mapping for pandas.

Note: the `result_type` model must match the actual output column names. Polars drops the right-side join key in a join; pandas keeps it. Polars `group_by` keeps the group key name; the agg output uses whatever alias you give the expression.

## Migrating existing DataFrames

Already have raw pandas/polars dataframes (loaded from CSV, a database, ...) and want typed wrappers for them? Kickstart the migration by generating a `BaseDfModel` straight from the dataframe — no need to write the model by hand. `PolarsModelGenerator` / `PandasModelGenerator` map each column's dtype to a Python type via the dtype mapping:

```python
from pathlib import Path

import polars as pl

from tyframe.code_gen.polars.polars_model_generator import PolarsModelGenerator
from tyframe.code_gen.pydantic_model_generator import PydanticModelGeneratorConfig

df = pl.read_csv('transactions.csv')  # any existing polars DataFrame

generator = PolarsModelGenerator(PydanticModelGeneratorConfig(), generated_class_suffix='')
generator.generate_model_file(df, Path('src/models'), 'Transaction')
```

This writes `src/models/transaction.py`:

```python
from tyframe.base_df_model.base_df_model import BaseDfModel


class Transaction(BaseDfModel):
    customer_id: int
    amount: float
    region: str
```

(`generate_model_class(df, 'Transaction')` returns the same code as a string if you prefer to inspect or post-process it. Use `PandasModelGenerator` for pandas dataframes.)

Then generate the wrapper with the CLI as usual — run it from your project root with the models importable, e.g. `PYTHONPATH=src`:

```bash
PYTHONPATH=src tyframe generate-typed-wrapper --input-path src/models --output-path src/generated --df-type polars --class-suffix Pl
```

Now onboard the existing dataframe: wrap it once and you get validation plus typed column access everywhere:

```python
import polars as pl

from generated import TransactionPl
from tyframe.validation.polars import PolarsValidator

df = pl.read_csv('transactions.csv')
typed = TransactionPl(df, PolarsValidator())  # validates columns/dtypes against Transaction

typed.amount_col  # pl.Series — typed access to the amount column
typed.filter(pl.col(typed.amount) > 100)  # still a TransactionPl, calls chain
```

## Custom base class: add your own methods to every generated wrapper

Subclass the built-in base (e.g. `TypedPolarsDataFrame`) — keep it generic over the model type, exactly like the built-in bases — and add your own methods, e.g. a `read_csv` loader. Then point the generator at it with `typed_df_base_class` in the config file, and every generated wrapper inherits from your class:

`my_pkg/csv_base.py`:

```python
from pathlib import Path
from typing import Any, Self

import polars as pl

from tyframe.base_df_model import BaseDfModel
from tyframe.typed_df.polars.typed_polars import TypedPolarsDataFrame
from tyframe.validation.polars import PolarsValidator


class CsvPolarsDataFrame[ModelType: BaseDfModel](TypedPolarsDataFrame[ModelType]):
    """Base for generated wrappers that can also load themselves from a CSV file."""

    @classmethod
    def read_csv(
        cls,
        path: str | Path,
        validator: PolarsValidator | None = None,
        **kwargs: Any,  # forwarded to pl.read_csv
    ) -> Self:
        """Load a CSV file and return it as a validated typed dataframe."""
        return cls(pl.read_csv(path, **kwargs), validator or PolarsValidator())
```

`tyframe_config.yaml`:

```yaml
col_property_suffix: '_col'
indentation_size: 4
typed_df_base_class: my_pkg.csv_base.CsvPolarsDataFrame
```

The generated wrapper now inherits your base instead of the built-in one:

```python
from my_pkg.csv_base import CsvPolarsDataFrame


#### CODE-GEN START
class TransactionPl(CsvPolarsDataFrame[Transaction]): ...


#### CODE-GEN END
```

```python
transactions = TransactionPl.read_csv('transactions.csv')  # validated TransactionPl
transactions.amount_col  # pl.Series
transactions.filter(pl.col(transactions.amount) > 100)  # still a TransactionPl, with all your custom methods
```

`typed_df_base_class` must be a dotted path (`module.ClassName`), and the class must stay subscriptable (generic over the model type), like the built-in bases — otherwise the generated `YourModelPl(YourBase[Model])` would not type-check. The same works for `TypedPandasDataFrame` / `TypedLazyPolarsDataFrame`. The generator validates at startup that the configured class is importable and actually a subclass of the built-in base for the chosen `--df-type` — e.g. `--df-type pandas` with a polars base fails immediately with a clear error instead of generating broken code. Regenerating into an existing output directory updates the base-class import in the file headers automatically. A runnable version lives in `src/examples` (`custom/csv_polars_base.py` + `config_custom_base.yaml`; `poe generate-example-wrappers` regenerates the example wrappers with it, and `uv run python -m examples.demo` shows `TransactionPl.read_csv` in action). For the full guide including pitfalls (df-type mismatch, genericity, `__init__` compatibility, config typos), see the [Custom base class guide](https://ffo-dev.github.io/tyframe/guides/custom-base-class/).

## Validation

Wrappers validate a raw dataframe against the model when constructed. Validation is split into column-level and row-level checks, each tuned with its own config passed as `column_config=` / `row_config=` to the validator. All column flags default to `False`; the row flag `validate_pk_uniqueness` defaults to `True` (see [Primary keys](#primary-keys)):

```python
import polars as pl

from tyframe.validation.config import TyframeColumnValidation
from tyframe.validation.polars import PolarsValidator

# default: strict — extra or missing columns raise ExtraColumnsError / MissingColumnsError
strict = PolarsValidator()

# lenient: columns the model does not declare are dropped instead of raising
drop_extra = PolarsValidator(column_config=TyframeColumnValidation(drop_extra_columns=True))

# fill columns that have a model default (e.g. `region: str = 'EU'`);
# missing columns without a default still raise MissingColumnsWithoutDefaultError
fill_defaults = PolarsValidator(column_config=TyframeColumnValidation(fill_with_default=True))

# also check column dtypes against the model field types (raises DtypeMismatchError)
check_dtypes = PolarsValidator(column_config=TyframeColumnValidation(validate_dtypes=True))

df = pl.DataFrame({'customer_id': [1], 'amount': [120.0], 'region': ['EU'], 'note': ['x']})
TransactionPl(df, drop_extra)  # 'note' column is dropped
TransactionPl(df, strict)  # raises ExtraColumnsError
```

Flags can be combined with `|` (or `&`), e.g. `TyframeColumnValidation(drop_extra_columns=True) | TyframeColumnValidation(validate_dtypes=True)`. `PandasValidator` and `LazyPolarsValidator` accept the same configs.

## Primary keys

Mark a column as primary key with `TyframeColumnConfig(pk=True)` — annotate as many columns as needed for a composite key. The annotated columns are collected on the model as `primary_keys`:

```python
from typing import Annotated

from tyframe.base_df_model import BaseDfModel
from tyframe.tagging import TyframeColumnConfig


class Customer(BaseDfModel):
    id: Annotated[int, TyframeColumnConfig(pk=True)]
    name: str


class OrderLine(BaseDfModel):
    order_id: Annotated[int, TyframeColumnConfig(pk=True)]
    line_no: Annotated[int, TyframeColumnConfig(pk=True)]
    qty: int


Customer.primary_keys  # ['id']
OrderLine.primary_keys  # ['order_id', 'line_no']
```

By default, every wrapper construction checks that the primary-key columns hold unique value combinations and raises `DuplicatePrimaryKeyError` otherwise — both when wrapping a raw dataframe and when building one from model instances:

```python
import polars as pl

from generated import CustomerPl
from tyframe.validation.exceptions import DuplicatePrimaryKeyError
from tyframe.validation.polars import PolarsValidator

df = pl.DataFrame({'id': [1, 1, 2], 'name': ['Ada', 'Grace', 'Alan']})
CustomerPl(
    df, PolarsValidator()
)  # raises DuplicatePrimaryKeyError: Duplicate values found in primary key column(s): ['id']
```

Disable the check with the row-level config:

```python
from tyframe.validation.config import TyframeRowValidation
from tyframe.validation.polars import PolarsValidator

lenient = PolarsValidator(row_config=TyframeRowValidation(validate_pk_uniqueness=False))
CustomerPl(df, lenient)  # duplicate ids allowed
```

Models without pk-annotated columns skip the check entirely.

## Column tags

Annotate fields with `TyframeColumnTags` to group columns by role, and retrieve them with `Model.columns_with_tag(tag)` (the generated wrapper exposes the same classmethod):

```python
from typing import Annotated

from tyframe.base_df_model import BaseDfModel
from tyframe.tagging import TyframeColumnTags


class Transaction(BaseDfModel):
    customer_id: Annotated[int, TyframeColumnTags('join_key')]
    amount: Annotated[float, TyframeColumnTags('total_price')]
    region: Annotated[str, TyframeColumnTags('region')]


Transaction.columns_with_tag('join_key')  # ['customer_id']
TransactionPl.columns_with_tag('region')  # ['region']
```

`TyframeTag` lists the built-in tags (`join_key`, `map_key`, `country`, `unit_price`, ...). To allow custom tags, subclass with your own tag type, e.g. `class MyModel(BaseDfModel[MyTag])` where `MyTag = TyframeTag | Literal['custom']` and annotate with `BaseColumnTags[MyTag]('custom')`.

## Performance

Column validation is lightweight: the cost scales with the **number of columns, not the number of rows**. 


`drop_extra_columns=True`:

| cols \ rows | 100 | 10,000 | 1,000,000 |
| --- | --- | --- | --- |
| 11 | 0.012 | 0.012 | 0.011 |
| 20 | 0.064 | 0.055 | 0.056 |
| 110 | 0.153 | 0.152 | 0.149 |

`fill_with_default=True`:

| cols \ rows | 100 | 10,000 | 1,000,000 |
| --- | --- | --- | --- |
| 1 | 0.001 | 0.001 | 0.001 |
| 5 | 0.060 | 0.057 | 0.057 |
| 95 | 0.083 | 0.083 | 0.087 |

(Combined `drop_extra_columns=True, fill_with_default=True`: 0.232 / 0.226 / 0.227 ms at 105 cols — still flat across rows.)

With `drop_extra_columns=True`, validating a 110-column polars frame costs ~0.15 ms whether it holds 100 rows or 1,000,000:

```python
import polars as pl

from tyframe.validation.polars import PolarsValidator

validator = PolarsValidator()
small = pl.DataFrame({'customer_id': range(100), 'amount': [1.0] * 100, 'region': ['EU'] * 100})
big = pl.DataFrame({'customer_id': range(1_000_000), 'amount': [1.0] * 1_000_000, 'region': ['EU'] * 1_000_000})

validator.validate(Transaction, small)  # ~0.001 ms
validator.validate(Transaction, big)  # ~0.001 ms — same: cost is per column, not per row
```

The project maintains a benchmark script to verify that future changes will not degrade the performance. Run it with `poe benchmark` to get the expected performance on your machine.

The one exception to "flat across rows" is the primary-key uniqueness check, which by design scales with the number of rows. PK-check benchmark (polars, single pk column, `validate_pk_uniqueness=True`):

| rows | 100 | 10,000 | 1,000,000 |
| --- | --- | --- | --- |
| mean (ms) | 0.051 | 0.097 | 2.848 |

With `validate_pk_uniqueness=False` the check is skipped and the cost stays flat (~0.001 ms at any row count).