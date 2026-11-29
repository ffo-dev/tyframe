"""Tests for the user-configured `typed_df_base_class` (custom base class for generated wrappers)."""

from pathlib import Path
from typing import Any

import pytest
from pydantic import ValidationError

from tests.test_code_gen.test_based_typed_df_generator.input_class.example_models import OneColModel
from tyframe.base_df_model.base_df_model import BaseDfModel
from tyframe.code_gen.based_typed_df_generator import BasedTypedDfGenerator, TypedDfGeneratorConfig
from tyframe.code_gen.pandas import PandasTypedDfGenerator
from tyframe.code_gen.polars import LazyPolarsTypedDfGenerator, PolarsTypedDfGenerator
from tyframe.typed_df.polars import TypedPolarsDataFrame


class CustomPlBase[ModelType: BaseDfModel[Any]](TypedPolarsDataFrame[ModelType]):  # pyright:ignore[reportExplicitAny]
    """A custom polars base class used to test typed_df_base_class generation and validation."""


# Dotted path to CustomPlBase; must be importable because the generator validates it at startup.
CUSTOM_BASE = f'{__name__}.CustomPlBase'
CUSTOM_BASE_NAME = 'CustomPlBase'
CUSTOM_BASE_IMPORT = f'from {__name__} import {CUSTOM_BASE_NAME}'


def test_class_definition_uses_custom_base_class() -> None:
    """The generated class inherits from the configured base, still parameterized with the model."""
    generator = PolarsTypedDfGenerator(config=TypedDfGeneratorConfig(typed_df_base_class=CUSTOM_BASE))

    assert generator.generate_class_definition(OneColModel) == f'class OneColModelPl({CUSTOM_BASE_NAME}[OneColModel]):'


def test_base_class_import_uses_custom_base_class() -> None:
    """The generated file imports the configured base instead of the built-in one."""
    generator = PolarsTypedDfGenerator(config=TypedDfGeneratorConfig(typed_df_base_class=CUSTOM_BASE))

    assert generator.typed_df_base_class_import() == CUSTOM_BASE_IMPORT
    imports = generator.generate_imports(OneColModel)
    assert CUSTOM_BASE_IMPORT in imports
    assert not any('tyframe.typed_df' in line for line in imports)


def test_full_class_output_uses_custom_base_class() -> None:
    """The whole generated file references the custom base and never a built-in one."""
    generator = PolarsTypedDfGenerator(config=TypedDfGeneratorConfig(typed_df_base_class=CUSTOM_BASE))

    output = generator.generate_typed_df_class(OneColModel)

    assert CUSTOM_BASE_IMPORT in output
    assert f'class OneColModelPl({CUSTOM_BASE_NAME}[OneColModel]):' in output
    for builtin in ('TypedPolarsDataFrame', 'TypedPandasDataFrame', 'TypedLazyPolarsDataFrame'):
        assert builtin not in output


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
        TypedDfGeneratorConfig(typed_df_base_class='CustomPlBase')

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
    assert CUSTOM_BASE_IMPORT in content
    assert f'class OneColModelPl({CUSTOM_BASE_NAME}[OneColModel]):' in content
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
    assert CUSTOM_BASE_NAME not in content


def test_custom_base_class_matching_df_type_is_accepted() -> None:
    """A subclass of the built-in base for this df-type passes validation."""
    generator = PolarsTypedDfGenerator(config=TypedDfGeneratorConfig(typed_df_base_class=CUSTOM_BASE))

    assert generator.typed_df_name() == CUSTOM_BASE_NAME
    assert generator.typed_df_base_class_import() == CUSTOM_BASE_IMPORT


def test_builtin_base_class_as_custom_base_is_accepted() -> None:
    """Pointing typed_df_base_class at the built-in base itself is a no-op but valid."""
    generator = PolarsTypedDfGenerator(
        config=TypedDfGeneratorConfig(typed_df_base_class='tyframe.typed_df.polars.typed_polars.TypedPolarsDataFrame')
    )

    assert generator.typed_df_name() == 'TypedPolarsDataFrame'


@pytest.mark.parametrize(
    'generator_type',
    [PandasTypedDfGenerator, LazyPolarsTypedDfGenerator],
)
def test_custom_base_class_mismatching_df_type_is_rejected(generator_type: type[BasedTypedDfGenerator]) -> None:
    """A polars base with --df-type pandas/lazy_polars fails fast instead of generating broken code."""
    with pytest.raises(TypeError, match='must be a subclass of'):
        generator_type(config=TypedDfGeneratorConfig(typed_df_base_class=CUSTOM_BASE))


def test_custom_base_class_unimportable_is_rejected() -> None:
    """A dotted path that cannot be imported fails with a clear error."""
    with pytest.raises(ValueError, match='Cannot import typed_df_base_class'):
        PolarsTypedDfGenerator(config=TypedDfGeneratorConfig(typed_df_base_class='no.such.module.Base'))


def test_config_rejects_unknown_keys(tmp_path: Path) -> None:
    """Unknown config keys are rejected so a typo does not silently fall back to the default base."""
    config_file = tmp_path / 'config.yml'
    config_file.write_text("typed_df_base_clas: 'my_pkg.base.MyBase'\n")

    with pytest.raises(ValidationError, match='typed_df_base_clas'):
        TypedDfGeneratorConfig.from_file(config_file)
