from dataclasses import dataclass, field

DEFAULT_OUTPUT_DIR = "data"
DEFAULT_LOCALE = "ko_KR"


@dataclass
class GeneratorConfig:
    schema_name: str
    count: int
    output_dir: str = DEFAULT_OUTPUT_DIR
    locale: str = DEFAULT_LOCALE
    seed: int | None = None
    extra_schema_dirs: list[str] = field(default_factory=list)
