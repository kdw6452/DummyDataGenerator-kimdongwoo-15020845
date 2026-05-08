import pytest

from dummygen.config import GeneratorConfig


@pytest.fixture
def basic_config(tmp_path):
    return GeneratorConfig(
        schema_name="user",
        count=5,
        output_dir=str(tmp_path),
        seed=42,
    )
