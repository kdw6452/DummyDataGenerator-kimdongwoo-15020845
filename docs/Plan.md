# Plan: DummyDataGenerator PoC

> 마일스톤 구조는 [DataMonitor plan.md](https://github.com/kdw6452/DataMonitor-kimdongwoo-15020845/blob/main/docs/plan.md)의 M0–M6 방식을 따른다.

---

## 마일스톤 개요

| ID | 마일스톤 | 주요 산출물 |
|----|----------|-------------|
| M0 | 프로젝트 스캐폴딩 | 디렉토리 구조, CLAUDE.md, requirements.txt |
| M1 | 스키마 정의 | `FieldSpec`, `SchemaSpec`, 내장 3종 스키마 |
| M2 | 데이터 생성 엔진 | `DummyGenerator`, 필드 타입별 생성 로직 |
| M3 | JSON Repository 연동 | `JsonRepository` 어댑터, 원자적 쓰기 |
| M4 | CLI 통합 | `generate`, `seed`, `clear`, `list-schemas` 명령 |
| M5 | Seeder | 내장 시나리오 데이터셋 (`basic`, `large`) |
| M6 | 품질 보증 | 테스트 커버리지 ≥ 70%, 린팅, 타입 검사 |

---

## M0 — 프로젝트 스캐폴딩

- [ ] 디렉토리 구조 생성 (`dummygen/`, `tests/`, `docs/`, `data/`, `schemas/`)
- [ ] `requirements.txt` 작성
- [ ] `.gitignore` 작성 (`data/`, `__pycache__/`, `.mypy_cache/`)
- [ ] `CLAUDE.md` 작성

---

## M1 — 스키마 정의

- [ ] `schema/base.py`: `FieldSpec`, `SchemaSpec` dataclass 정의
- [ ] `schema/builtin.py`: `user`, `product`, `order` 내장 스키마 구현
  - `user`: id, name, email, age, is_active, created_at
  - `product`: id, name, price, category, stock, created_at
  - `order`: id, user_id, product_id, quantity, total_price, status, ordered_at
- [ ] `schema/loader.py`: YAML/JSON 파일에서 `SchemaSpec` 로드
- [ ] 테스트: `tests/test_schema.py`

---

## M2 — 데이터 생성 엔진

- [ ] `generator.py`: `DummyGenerator` 클래스
  - `__init__(config: GeneratorConfig)`
  - `generate(schema: SchemaSpec, count: int) -> list[dict]`
  - 필드 타입별 내부 메서드: `_gen_name`, `_gen_email`, `_gen_int`, 등
- [ ] `config.py`: `GeneratorConfig` dataclass, 상수 정의
- [ ] `exceptions.py`: `SchemaNotFoundError`, `SchemaParseError`
- [ ] 테스트: `tests/test_generator.py`
  - 각 필드 타입 생성 검증
  - `seed` 옵션으로 재현성 확인
  - nullable 필드 비율 검증

---

## M3 — JSON Repository 연동

- [ ] `repository.py`: DataPersistence PoC의 `BaseRepository` ABC + `JsonRepository` 이식
  - `create(data: dict) -> dict`
  - `read(record_id: str) -> dict`
  - `read_all() -> list[dict]`
  - `update(record_id: str, data: dict) -> dict`
  - `delete(record_id: str) -> None`
  - `clear() -> None` ← 신규 추가
- [ ] 원자적 쓰기: `os.replace()` (DataPersistence PoC 동일)
- [ ] 테스트: `tests/test_repository.py`

---

## M4 — CLI 통합

- [ ] `__main__.py`: `argparse` 기반 CLI 구현
  - `generate --schema STR --count INT [--output DIR] [--seed INT]`
  - `seed --scenario STR`
  - `clear --collection STR [--confirm]`
  - `list-schemas`
- [ ] Rich 진행 표시: `rich.Progress`로 생성 진행률 표시
- [ ] 테스트: `tests/test_cli.py` (subprocess 또는 argparse 직접 호출)

---

## M5 — Seeder

- [ ] `seeder.py`: `Seeder` 클래스
  - `basic` 시나리오: user 10명, product 20개, order 30건
  - `large` 시나리오: user 1,000명, product 500개, order 5,000건
- [ ] `seed` 명령과 연동
- [ ] 테스트: `tests/test_seeder.py`

---

## M6 — 품질 보증

- [ ] 커버리지 측정: `pytest --cov=dummygen --cov-report=term-missing`
- [ ] 린팅 통과: `flake8 dummygen tests`
- [ ] 타입 검사 통과: `mypy dummygen`
- [ ] `main.py` 데모 스크립트 작성 (전체 흐름 시연)
- [ ] DataMonitor PoC와 연동 확인: 생성된 JSON 파일을 DataMonitor로 모니터링

---

## 의존성 그래프

```
M0 → M1 → M2 → M3 → M4
                     ↗
              M1 → M5 → M4
M4, M5 → M6
```

---

## 개발 명령 참조

```bash
# 테스트
pytest tests/ -v

# 커버리지
pytest --cov=dummygen --cov-report=term-missing

# 린팅
flake8 dummygen tests

# 타입 검사
mypy dummygen

# 실행 예시
python -m dummygen generate --schema user --count 100
python -m dummygen seed --scenario basic
python -m dummygen clear --collection users --confirm
```
