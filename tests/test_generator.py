import pytest

from dummygen.config import GeneratorConfig
from dummygen.generator import DummyGenerator
from dummygen.schema.base import FieldSpec, SchemaSpec
from dummygen.schema.loader import load_schema


@pytest.fixture
def user_schema():
    return load_schema("user")


@pytest.fixture
def gen(basic_config):
    return DummyGenerator(basic_config)


def test_generate_correct_count(gen, user_schema):
    records = gen.generate(user_schema)
    assert len(records) == 5


def test_generate_has_required_fields(gen, user_schema):
    records = gen.generate(user_schema)
    for r in records:
        assert "id" in r
        assert "name" in r
        assert "email" in r


def test_generate_reproducible_with_seed(user_schema):
    config_a = GeneratorConfig(schema_name="user", count=3, seed=99)
    config_b = GeneratorConfig(schema_name="user", count=3, seed=99)
    records_a = DummyGenerator(config_a).generate(user_schema)
    records_b = DummyGenerator(config_b).generate(user_schema)
    assert records_a == records_b


def test_generate_int_field_in_range():
    schema = SchemaSpec(
        collection="test",
        fields=[FieldSpec(name="score", type="int", options={"min": 10, "max": 20})],
    )
    config = GeneratorConfig(schema_name="test", count=50, seed=1)
    records = DummyGenerator(config).generate(schema)
    for r in records:
        assert 10 <= r["score"] <= 20


def test_generate_enum_field_valid_choice():
    choices = ["a", "b", "c"]
    schema = SchemaSpec(
        collection="test",
        fields=[FieldSpec(name="kind", type="enum", options={"choices": choices})],
    )
    config = GeneratorConfig(schema_name="test", count=20, seed=2)
    records = DummyGenerator(config).generate(schema)
    for r in records:
        assert r["kind"] in choices


def test_generate_nullable_field_produces_none():
    schema = SchemaSpec(
        collection="test",
        fields=[FieldSpec(name="note", type="text", nullable=True, nullable_rate=1.0)],
    )
    config = GeneratorConfig(schema_name="test", count=10, seed=3)
    records = DummyGenerator(config).generate(schema)
    assert all(r["note"] is None for r in records)


def test_generate_float_decimal_places():
    schema = SchemaSpec(
        collection="test",
        fields=[FieldSpec(name="price", type="float", options={"min": 1.0, "max": 100.0, "decimal_places": 2})],
    )
    config = GeneratorConfig(schema_name="test", count=20, seed=4)
    records = DummyGenerator(config).generate(schema)
    for r in records:
        assert round(r["price"], 2) == r["price"]
