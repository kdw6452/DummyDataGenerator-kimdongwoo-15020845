from dataclasses import dataclass, field


@dataclass
class FieldSpec:
    name: str
    type: str  # name|email|int|float|bool|date|uuid|enum|text
    options: dict = field(default_factory=dict)
    nullable: bool = False
    nullable_rate: float = 0.0


@dataclass
class SchemaSpec:
    collection: str
    fields: list[FieldSpec]
