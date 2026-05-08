import random
import uuid

from faker import Faker

from .config import GeneratorConfig
from .schema.base import FieldSpec, SchemaSpec


class DummyGenerator:
    def __init__(self, config: GeneratorConfig) -> None:
        self._config = config
        self._faker = Faker(config.locale)
        if config.seed is not None:
            Faker.seed(config.seed)
            random.seed(config.seed)

    def generate(self, schema: SchemaSpec) -> list[dict]:
        return [self._generate_record(schema.fields) for _ in range(self._config.count)]

    def _generate_record(self, fields: list[FieldSpec]) -> dict:
        record = {}
        for field in fields:
            if field.nullable and random.random() < field.nullable_rate:
                record[field.name] = None
            else:
                record[field.name] = self._generate_field(field)
        return record

    def _generate_field(self, field: FieldSpec) -> object:
        opts = field.options
        match field.type:
            case "name":
                return self._faker.name()
            case "email":
                return self._faker.email()
            case "int":
                return random.randint(opts.get("min", 0), opts.get("max", 100))
            case "float":
                value = random.uniform(opts.get("min", 0.0), opts.get("max", 1.0))
                dp = opts.get("decimal_places", 2)
                return round(value, dp)
            case "bool":
                rate = opts.get("true_rate", 0.5)
                return random.random() < rate
            case "date":
                start = opts.get("start_date", "-5y")
                end = opts.get("end_date", "today")
                return self._faker.date_between(start_date=start, end_date=end).isoformat()
            case "uuid":
                # uuid4 내부는 os.urandom을 사용해 random.seed의 영향을 받지 않으므로
                # 시드 재현성을 위해 random 기반으로 생성
                return str(uuid.UUID(int=random.getrandbits(128), version=4))
            case "enum":
                return random.choice(opts["choices"])
            case "text":
                nb = opts.get("nb_sentences", 3)
                return self._faker.sentence(nb_words=nb * 5)
            case _:
                return None
