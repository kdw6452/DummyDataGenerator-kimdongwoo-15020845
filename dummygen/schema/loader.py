import json
from pathlib import Path

import yaml

from ..exceptions import SchemaNotFoundError, SchemaParseError
from .base import FieldSpec, SchemaSpec
from .builtin import BUILTIN_SCHEMAS


def load_schema(name: str, extra_dirs: list[str] | None = None) -> SchemaSpec:
    if name in BUILTIN_SCHEMAS:
        return BUILTIN_SCHEMAS[name]

    for dir_path in (extra_dirs or []):
        for ext in ("yaml", "yml", "json"):
            path = Path(dir_path) / f"{name}.{ext}"
            if path.exists():
                return _parse_file(path)

    raise SchemaNotFoundError(f"스키마를 찾을 수 없습니다: '{name}'")


def list_schemas(extra_dirs: list[str] | None = None) -> list[str]:
    names = list(BUILTIN_SCHEMAS.keys())
    for dir_path in (extra_dirs or []):
        for path in Path(dir_path).glob("*.yaml"):
            names.append(path.stem)
        for path in Path(dir_path).glob("*.json"):
            names.append(path.stem)
    return sorted(set(names))


def _parse_file(path: Path) -> SchemaSpec:
    try:
        text = path.read_text(encoding="utf-8")
        data = yaml.safe_load(text) if path.suffix in (".yaml", ".yml") else json.loads(text)
        fields = [FieldSpec(**f) for f in data["fields"]]
        return SchemaSpec(collection=data["collection"], fields=fields)
    except Exception as e:
        raise SchemaParseError(f"스키마 파싱 실패 ({path}): {e}") from e
