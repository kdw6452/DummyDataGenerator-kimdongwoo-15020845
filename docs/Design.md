# Design: DummyDataGenerator PoC

> **공통 설계 참조** (중복 기재 생략)
> - JSON Repository 패턴, 원자적 쓰기, CRUD 인터페이스 → [DataPersistence Design.md](https://github.com/kdw6452/DataPersistence-kimdongwoo-15020845/blob/main/docs/Design.md)
> - JSON 파일 포맷, flatten/diff 알고리즘 → [DataMonitor Design.md](https://github.com/kdw6452/DataMonitor-kimdongwoo-15020845/blob/main/docs/Design.md)

---

## 1. 아키텍처 개요

```
┌─────────────────────────────────────────────────┐
│                   CLI (__main__.py)             │
│          argparse / 명령 라우팅                  │
└────────────┬────────────────────────────────────┘
             │
      ┌──────▼──────┐        ┌──────────────────┐
      │  Generator  │        │  SchemaLoader    │
      │  (core)     │◄───────│  built-in / file │
      └──────┬──────┘        └──────────────────┘
             │ 생성된 dict[]
      ┌──────▼──────┐
      │  Repository │  ← DataPersistence PoC의
      │  (adapter)  │    BaseRepository / JsonRepository 재사용
      └──────┬──────┘
             │ data/{collection}.json
      ┌──────▼──────┐
      │  JSON File  │  ← DataMonitor PoC가 감시하는 동일 파일
      └─────────────┘
```

---

## 2. 모듈 구조

```
dummygen/
├── __init__.py
├── __main__.py          # CLI 진입점
├── config.py            # 상수, GeneratorConfig dataclass
├── schema/
│   ├── __init__.py
│   ├── base.py          # FieldSpec dataclass, SchemaSpec dataclass
│   ├── builtin.py       # user / product / order 내장 스키마
│   └── loader.py        # YAML·JSON 파일에서 커스텀 스키마 로드
├── generator.py         # DummyGenerator: 스키마 → dict 생성
├── repository.py        # JsonRepository (DataPersistence PoC 재사용)
│                        # BaseRepository ABC도 동일 위치 정의
├── seeder.py            # Seeder: 시나리오 데이터셋 정의 및 실행
└── exceptions.py        # 공통 예외 (DataPersistence PoC와 동일 구조)
```

> `repository.py`와 `exceptions.py`는 DataPersistence PoC의 동명 파일과 동일한 인터페이스를 유지한다.
> 프로젝트 간 코드를 공유할 때는 공통 패키지로 추출하는 것을 권장한다.

---

## 3. 핵심 데이터 모델

### FieldSpec (schema/base.py)

```python
@dataclass
class FieldSpec:
    name: str
    type: str            # "name" | "email" | "int" | "float" | "bool"
                         # "date" | "uuid" | "enum" | "text"
    options: dict        # type별 추가 옵션 (min, max, choices, locale 등)
    nullable: bool = False
    nullable_rate: float = 0.0
```

### SchemaSpec (schema/base.py)

```python
@dataclass
class SchemaSpec:
    collection: str      # DB 컬렉션 이름 (= JSON 파일명)
    fields: list[FieldSpec]
```

### GeneratorConfig (config.py)

```python
@dataclass
class GeneratorConfig:
    schema_name: str
    count: int           # 생성 건수
    output_dir: str = "data"
    locale: str = "ko_KR"
    seed: int | None = None   # 재현 가능한 난수 시드
```

---

## 4. 필드 타입 생성 전략

| type | 생성 방법 | 주요 옵션 |
|------|-----------|-----------|
| `name` | `Faker.name()` | `locale` |
| `email` | `Faker.email()` | — |
| `int` | `random.randint` | `min`, `max` |
| `float` | `random.uniform` | `min`, `max`, `decimal_places` |
| `bool` | `random.choice([True, False])` | `true_rate` |
| `date` | `Faker.date_between` | `start_date`, `end_date` |
| `uuid` | `uuid.uuid4()` | — |
| `enum` | `random.choice` | `choices: list` |
| `text` | `Faker.sentence` / `Faker.paragraph` | `nb_sentences` |

> Faker 라이브러리(`faker` PyPI 패키지) 활용. locale 기본값 `ko_KR`.

---

## 5. JSON DB 파일 포맷

DataPersistence PoC와 **동일한 포맷** 사용 (중복 기재 생략):

```json
{
  "550e8400-e29b-41d4-a716-446655440000": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "홍길동",
    "email": "hong@example.com",
    "created_at": "2026-05-08T10:00:00+09:00",
    "updated_at": "2026-05-08T10:00:00+09:00"
  }
}
```

→ 이 형식은 DataMonitor PoC의 `load_file()` / `flatten()` 함수로 즉시 모니터링 가능.

---

## 6. CLI 설계

```
dummygen
├── generate   --schema STR  --count INT  [--output DIR]  [--seed INT]
├── seed       --scenario STR
├── clear      --collection STR  [--confirm]
└── list-schemas
```

`generate` 흐름:
1. `SchemaLoader` → `SchemaSpec` 로드
2. `DummyGenerator(config).generate(schema_spec)` → `list[dict]`
3. `JsonRepository(collection, output_dir)` → `.create(record)` 반복

---

## 7. 오류 처리

DataPersistence PoC의 예외 구조 그대로 계승:

| 예외 | 발생 조건 |
|------|-----------|
| `RecordNotFoundError` | read/update/delete 시 ID 없음 |
| `SchemaNotFoundError` | 지정 스키마 이름 없음 (신규) |
| `SchemaParseError` | 커스텀 스키마 파일 파싱 실패 (신규) |

---

## 8. 의존성

```
faker>=24.0          # 더미 데이터 생성
pyyaml>=6.0          # 커스텀 스키마 YAML 로드
rich>=13.0           # 진행 표시 (DataMonitor PoC 동일 버전)
pytest>=8.0          # 테스트
flake8>=7.0          # 린팅
mypy>=1.0            # 타입 검사
```
