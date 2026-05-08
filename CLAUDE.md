# CLAUDE.md — DummyDataGenerator PoC

## 프로젝트 개요

테스트용 더미 데이터를 생성하여 JSON 기반 DB에 저장하는 CLI 도구.
DataPersistence PoC의 Repository 패턴과 DataMonitor PoC의 JSON 파일 형식을 공유한다.

> **참조 PoC**
> - [DataPersistence PoC](https://github.com/kdw6452/DataPersistence-kimdongwoo-15020845) — JSON Repository, CRUD, 원자적 쓰기
> - [DataMonitor PoC](https://github.com/kdw6452/DataMonitor-kimdongwoo-15020845) — JSON 파일 감시, Rich 렌더러

---

## 디렉토리 구조

```
DummyDataGenerator_PoC/
├── CLAUDE.md
├── requirements.txt
├── main.py                  # 전체 흐름 시연 스크립트
├── dummygen/
│   ├── __init__.py
│   ├── __main__.py          # CLI 진입점 (argparse)
│   ├── config.py            # GeneratorConfig dataclass, 상수
│   ├── generator.py         # DummyGenerator
│   ├── repository.py        # BaseRepository ABC + JsonRepository
│   ├── seeder.py            # Seeder (시나리오 데이터셋)
│   ├── exceptions.py        # RecordNotFoundError, SchemaNotFoundError 등
│   └── schema/
│       ├── __init__.py
│       ├── base.py          # FieldSpec, SchemaSpec dataclass
│       ├── builtin.py       # user / product / order 내장 스키마
│       └── loader.py        # YAML/JSON 파일에서 커스텀 스키마 로드
├── schemas/                 # 커스텀 스키마 YAML/JSON 파일 위치
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_schema.py
│   ├── test_generator.py
│   ├── test_repository.py
│   ├── test_cli.py
│   └── test_seeder.py
├── data/                    # 런타임 생성 JSON DB (git 제외)
└── docs/
    ├── PRD.md
    ├── Design.md
    └── Plan.md
```

---

## 개발 명령

```bash
# 의존성 설치
pip install -r requirements.txt

# 테스트 실행
pytest tests/ -v

# 커버리지 측정
pytest --cov=dummygen --cov-report=term-missing

# 린팅
flake8 dummygen tests

# 타입 검사
mypy dummygen

# 데모 실행
python main.py

# CLI 사용 예시
python -m dummygen generate --schema user --count 100
python -m dummygen generate --schema product --count 50 --output data
python -m dummygen seed --scenario basic
python -m dummygen clear --collection users --confirm
python -m dummygen list-schemas
```

---

## 핵심 설계 원칙

1. **Repository 패턴**: DataPersistence PoC와 동일한 `BaseRepository` ABC 준수. 저장소 교체 시 클라이언트 코드 변경 없음.
2. **원자적 쓰기**: `os.replace()` 사용 — DataPersistence PoC와 동일 방식.
3. **JSON 파일 형식**: DataMonitor PoC가 즉시 감시할 수 있는 동일 포맷 유지.
4. **순수 함수 우선**: `generator.py`의 데이터 생성 로직은 사이드 이펙트 없는 순수 함수로 구성.
5. **타입 힌트 필수**: Python 3.11+ 문법(`str | None` 등) 사용.

---

## 테스트 방침

- `pytest`의 `tmp_path` 픽스처로 JSON 파일 격리 (DataPersistence PoC 동일)
- `seed` 옵션으로 난수 고정 → 재현 가능한 테스트
- 커버리지 목표: ≥ 70%

---

## 참조 문서

| 문서 | 위치 |
|------|------|
| 제품 요구사항 | `docs/PRD.md` |
| 기술 설계 | `docs/Design.md` |
| 구현 계획 | `docs/Plan.md` |
