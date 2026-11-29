# Custom base class: add your own methods to generated wrappers

Generated wrappers inherit from a built-in base (`TypedPolarsDataFrame`, `TypedPandasDataFrame`, `TypedLazyPolarsDataFrame`). You can subclass that base, add your own methods — e.g. a `read_csv` loader — and point the generator at your class via `typed_df_base_class` in the config. Every generated wrapper then inherits from your class and exposes your methods.

A runnable version of everything below lives in `src/examples` (`custom/csv_polars_base.py` + `config_custom_base.yaml`): `poe generate-example-wrappers` regenerates the example wrappers with the custom base, and `uv run python -m examples.demo` shows `TransactionPl.read_csv(...)` in action.

## 1. Write your base class

Subclass the built-in base **for the df-type you generate with**, keep it generic over the model type (exactly like the built-in bases), and add your methods:

```python
# my_pkg/csv_base.py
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

For pandas, subclass `TypedPandasDataFrame` and use `pd.read_csv`; for `lazy_polars`, subclass `TypedLazyPolarsDataFrame` and use `pl.scan_csv` (its `_df` is a `pl.LazyFrame`, not a `pl.DataFrame`).

## 2. Point the generator config at it

```yaml
# tyframe_config.yaml
col_property_suffix: '_col'
indentation_size: 4
typed_df_base_class: my_pkg.csv_base.CsvPolarsDataFrame
```

`typed_df_base_class` must be a **dotted path** (`module.ClassName`), and the module must be importable in the process running the CLI (same requirement as your model modules).

## 3. Generate

```bash
tyframe generate-typed-wrapper --input-path src/models --output-path src/generated --df-type polars --class-suffix Pl --config-path tyframe_config.yaml
```

The generated wrapper now inherits your base:

```python
from my_pkg.csv_base import CsvPolarsDataFrame


#### CODE-GEN START
class TransactionPl(CsvPolarsDataFrame[Transaction]):
    model: type[Transaction] = Transaction
    ...


#### CODE-GEN END
```

## 4. Use it

```python
transactions = TransactionPl.read_csv('transactions.csv')  # validated TransactionPl
transactions.amount_col  # pl.Series
transactions.filter(pl.col(transactions.amount) > 100)  # still a TransactionPl, custom methods included
```

## Pitfalls

- **Wrong df-type for your base.** The generator validates at startup that `typed_df_base_class` is a subclass of the built-in base for the chosen `--df-type`. `--df-type pandas` with a polars base fails immediately with `TypeError: ... must be a subclass of tyframe.typed_df.pandas.typed_pandas.TypedPandasDataFrame ...` instead of generating broken code. An unimportable path fails with `ValueError: Cannot import typed_df_base_class ...`.
- **The base must stay generic.** The generated class is emitted as `YourBase[Model]`, so your base must remain subscriptable (parameterized over the model type, as above). A concrete `class TransactionBase(TypedPolarsDataFrame[Transaction])` will not work as `typed_df_base_class`.
- **Config typos fail loudly.** Unknown keys in the config file are rejected (`extra='forbid'`), so a typo like `typed_df_base_clas:` raises a validation error rather than silently generating with the default base.
- **Keep `__init__` compatible.** Internally, wrapper operations (`filter`, `sort`, `distinct`, `union`, `select_to`) reconstruct the wrapper as `type(self)(df, validator, skip_validation=True)`. If you override `__init__` in your base, it must keep accepting `(input_data, validator, *, skip_validation=False)` — prefer adding classmethod constructors like `read_csv` over changing `__init__`.
- **Chaining returns the generated class, not your base.** `filter`/`sort`/etc. use `type(self)`, so a `TransactionPl` stays a `TransactionPl` (with your methods) through the chain. But calling `read_csv` on your base directly returns the base type — call loaders on the generated wrapper.
- **Keep the base in its own module, outside the output directory.** Regenerating into an existing output dir replaces the code between the `CODE-GEN` markers and updates the base-class import in the file header automatically; your methods below `CODE-GEN END` are preserved. A base class placed inside the output directory would mix with generated files.
- **Validate in your loaders.** Pass a (configured) validator when constructing from raw data — that is what enforces columns, defaults and primary-key uniqueness. `skip_validation=True` is for internal, already-validated data only.
