import pytest

from dummygen.exceptions import SchemaNotFoundError, SchemaParseError
from dummygen.schema.base import FieldSpec, SchemaSpec
from dummygen.schema.builtin import BUILTIN_SCHEMAS
from dummygen.schema.loader import list_schemas, load_schema


def test_builtin_schemas_exist():
    for name in ("user", "product", "order"):
        assert name in BUILTIN_SCHEMAS


def test_load_builtin_user():
    schema = load_schema("user")
    assert isinstance(schema, SchemaSpec)
    assert schema.collection == "users"
    field_names = [f.name for f in schema.fields]
    assert "id" in field_names
    assert "email" in field_names


def test_load_unknown_schema_raises():
    with pytest.raises(SchemaNotFoundError):
        load_schema("nonexistent_schema_xyz")


def test_list_schemas_includes_builtins():
    names = list_schemas()
    assert "user" in names
    assert "product" in names
    assert "order" in names


def test_load_custom_schema_from_yaml(tmp_path):
    schema_file = tmp_path / "custom.yaml"
    schema_file.write_text(
        "collection: customs\nfields:\n  - name: id\n    type: uuid\n  - name: label\n    type: text\n",
        encoding="utf-8",
    )
    schema = load_schema("custom", extra_dirs=[str(tmp_path)])
    assert schema.collection == "customs"
    assert len(schema.fields) == 2


def test_load_malformed_yaml_raises(tmp_path):
    bad_file = tmp_path / "bad.yaml"
    bad_file.write_text("collection: x\nfields: not_a_list\n", encoding="utf-8")
    with pytest.raises(SchemaParseError):
        load_schema("bad", extra_dirs=[str(tmp_path)])


def test_field_spec_defaults():
    f = FieldSpec(name="x", type="int")
    assert f.nullable is False
    assert f.nullable_rate == 0.0
    assert f.options == {}
