from .config import GeneratorConfig
from .generator import DummyGenerator
from .repository import JsonRepository
from .schema.loader import load_schema

SCENARIOS: dict[str, dict[str, int]] = {
    "basic": {"user": 10, "product": 20, "order": 30},
    "large": {"user": 1000, "product": 500, "order": 5000},
}


class Seeder:
    def __init__(self, output_dir: str = "data", locale: str = "ko_KR") -> None:
        self._output_dir = output_dir
        self._locale = locale

    def run(self, scenario: str) -> dict[str, int]:
        if scenario not in SCENARIOS:
            raise ValueError(f"알 수 없는 시나리오: '{scenario}'. 사용 가능: {list(SCENARIOS.keys())}")

        plan = SCENARIOS[scenario]
        results: dict[str, int] = {}

        for schema_name, count in plan.items():
            schema = load_schema(schema_name)
            config = GeneratorConfig(
                schema_name=schema_name,
                count=count,
                output_dir=self._output_dir,
                locale=self._locale,
            )
            gen = DummyGenerator(config)
            repo = JsonRepository(schema.collection, self._output_dir)
            records = gen.generate(schema)
            for record in records:
                repo.create(record)
            results[schema_name] = count

        return results
