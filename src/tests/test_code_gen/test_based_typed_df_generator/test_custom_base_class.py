"""Tests for the user-configured `typed_df_base_class` (custom base class for generated wrappers)."""

from pathlib import Path

import pytest
from pydantic import ValidationError

from tests.test_code_gen.test_based_typed_df_generator.input_class.example_models import OneColModel
from tyframe.code_gen.based_typed_df_generator import BasedTypedDfGenerator, TypedDfGeneratorConfig
from tyframe.code_gen.pandas import PandasTypedDfGenerator
from tyframe.code_gen.polars import LazyPolarsTypedDfGenerator, PolarsTypedDfGenerator

CUSTOM_BASE = 'my_pkg.base.CsvPolarsDataFrame'

GENERATORS = [
    (PolarsTypedDfGenerator, 'Pl'),
    (LazyPolarsTypedDfGenerator, 'Lpl'),
    (PandasTypedDfGenerator, 'Pd'),
]


@pytest.mark.parametrize(('generator_type', 'suffix'), GENERATORS)
def test_class_definition_uses_custom_base_class(
    generator_type: type[BasedTypedDfGenerator],
    suffix: str,
) -> None:
    """The generated class inherits from the configured base, still parameterized with the model."""
    generator = generator_type(config=TypedDfGeneratorConfig(typed_df_base_class=CUSTOM_BASE))

    assert (
        generator.generate_class_definition(OneColModel)
        == f'class OneColModel{suffix}(CsvPolarsDataFrame[OneColModel]):'
    )


@pytest.mark.parametrize(('generator_type', 'suffix'), GENERATORS)
def test_base_class_import_uses_custom_base_class(
    generator_type: type[BasedTypedDfGenerator],
    suffix: str,  # noqa: ARG001
) -> None:
    """The generated file imports the configured base instead of the built-in one."""
    generator = generator_type(config=TypedDfGeneratorConfig(typed_df_base_class=CUSTOM_BASE))

    assert generator.typed_df_base_class_import() == 'from my_pkg.base import CsvPolarsDataFrame'
    imports = generator.generate_imports(OneColModel)
    assert 'from my_pkg.base import CsvPolarsDataFrame' in imports
    assert not any('tyframe.typed_df' in line for line in imports)


@pytest.mark.parametrize(('generator_type', 'suffix'), GENERATORS)
def test_full_class_output_uses_custom_base_class(
    generator_type: type[BasedTypedDfGenerator],
    suffix: str,
) -> None:
    """The whole generated file references the custom base and never the built-in one."""
    generator = generator_type(config=TypedDfGeneratorConfig(typed_df_base_class=CUSTOM_BASE))

    output = generator.generate_typed_df_class(OneColModel)

    assert 'from my_pkg.base import CsvPolarsDataFrame' in output
    assert f'class OneColModel{suffix}(CsvPolarsDataFrame[OneColModel]):' in output
    assert 'TypedPolarsDataFrame' not in output
    assert 'TypedPandasDataFrame' not in output
    assert 'TypedLazyPolarsDataFrame' not in output


@pytest.mark.parametrize(
    ('generator_type', 'built_in_name'),
    [
        (PolarsTypedDfGenerator, 'TypedPolarsDataFrame'),
        (LazyPolarsTypedDfGenerator, 'TypedLazyPolarsDataFrame'),
        (PandasTypedDfGenerator, 'TypedPandasDataFrame'),
    ],
)
def test_default_base_class_unchanged_without_config(
    generator_type: type[BasedTypedDfGenerator],
    built_in_name: str,
) -> None:
    """Without `typed_df_base_class`, the built-in base is used as before."""
    generator = generator_type(config=TypedDfGeneratorConfig())

    assert generator.typed_df_name() == built_in_name
    assert built_in_name in generator.typed_df_base_class_import()
    assert f'({built_in_name}[OneColModel]):' in generator.generate_class_definition(OneColModel)


def test_typed_df_base_class_must_be_dotted_path() -> None:
    """A bare class name is rejected; a dotted path is required so the import can be generated."""
    with pytest.raises(ValidationError):
        TypedDfGeneratorConfig(typed_df_base_class='CsvPolarsDataFrame')

    assert TypedDfGeneratorConfig(typed_df_base_class=CUSTOM_BASE).typed_df_base_class == CUSTOM_BASE
    assert TypedDfGeneratorConfig().typed_df_base_class is None


def test_regeneration_updates_base_class_import(tmp_path: Path) -> None:
    """Regenerating an existing file updates both the class definition and the header import."""
    input_file = Path(__file__).parent / 'input_class' / 'example_models.py'
    output_path = tmp_path / 'output'

    PolarsTypedDfGenerator(config=TypedDfGeneratorConfig()).generate_for_input_path(input_file, output_path)
    generated_file = output_path / 'one_col_model_pl.py'
    assert 'from tyframe.typed_df.polars.typed_polars import TypedPolarsDataFrame' in generated_file.read_text()

    PolarsTypedDfGenerator(config=TypedDfGeneratorConfig(typed_df_base_class=CUSTOM_BASE)).generate_for_input_path(
        input_file, output_path
    )
    content = generated_file.read_text()
    assert 'from my_pkg.base import CsvPolarsDataFrame' in content
    assert 'class OneColModelPl(CsvPolarsDataFrame[OneColModel]):' in content
    assert 'TypedPolarsDataFrame' not in content


def test_regeneration_back_to_default_base_class(tmp_path: Path) -> None:
    """Switching the config back to the built-in base restores the original import."""
    input_file = Path(__file__).parent / 'input_class' / 'example_models.py'
    output_path = tmp_path / 'output'

    PolarsTypedDfGenerator(config=TypedDfGeneratorConfig(typed_df_base_class=CUSTOM_BASE)).generate_for_input_path(
        input_file, output_path
    )
    generated_file = output_path / 'one_col_model_pl.py'

    PolarsTypedDfGenerator(config=TypedDfGeneratorConfig()).generate_for_input_path(input_file, output_path)
    content = generated_file.read_text()
    assert 'from tyframe.typed_df.polars.typed_polars import TypedPolarsDataFrame' in content
    assert 'class OneColModelPl(TypedPolarsDataFrame[OneColModel]):' in content
    assert 'CsvPolarsDataFrame' not in content
