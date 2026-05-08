# PRD: DummyDataGenerator PoC

## 1. 개요

테스트용 더미 데이터를 생성하여 JSON 기반 DB에 저장하는 CLI 도구.

> **참조 PoC**
> - 데이터 영속성 처리: [DataPersistence PoC](https://github.com/kdw6452/DataPersistence-kimdongwoo-15020845) — JSON Repository 패턴, CRUD 인터페이스
> - 데이터 모니터링: [DataMonitor PoC](https://github.com/kdw6452/DataMonitor-kimdongwoo-15020845) — JSON 파일 감시, diff 엔진, Rich 렌더러

---

## 2. 목적 및 배경

단위 테스트·통합 테스트 시 실제 데이터와 유사한 더미 레코드를 신속하게 생성·주입할 수 있어야 한다.
DataPersistence PoC의 JsonRepository를 DB 계층으로 재사용하며, DataMonitor PoC와 동일한 JSON 파일 형식을 공유한다.

---

## 3. 사용자

| 역할 | 설명 |
|------|------|
| 개발자 | 기능 개발 중 로컬 테스트 데이터 필요 |
| QA 엔지니어 | 대량 레코드로 성능·경계값 테스트 |

---

## 4. 핵심 기능 (Functional Requirements)

### FR-01 스키마 선택
- 내장 스키마 타입 지원: `user`, `product`, `order`
- YAML/JSON 파일로 커스텀 스키마 정의 가능

### FR-02 더미 데이터 생성
- 지정한 스키마 타입으로 N건 레코드 생성
- 필드별 데이터 타입: `name`, `email`, `int`, `float`, `bool`, `date`, `uuid`, `enum`, `text`

### FR-03 JSON DB 저장
- DataPersistence PoC의 JsonRepository 인터페이스를 통해 저장
  - DB 파일 경로: `data/{collection}.json`
  - 레코드 키: UUID v4
- 중복 생성 방지: 동일 ID 재삽입 불가

### FR-04 DB 초기화
- 지정 컬렉션 전체 삭제 (`clear` 명령)

### FR-05 시드(Seed) 실행
- 미리 정의된 시나리오 데이터셋을 한 번에 삽입 (`seed` 명령)

### FR-06 CLI 인터페이스
```
python -m dummygen generate --schema user --count 100 --output data/users.json
python -m dummygen seed --scenario basic
python -m dummygen clear --collection users
python -m dummygen list-schemas
```

---

## 5. 비기능 요구사항 (Non-Functional Requirements)

| ID | 항목 | 기준 |
|----|------|------|
| NF-01 | 성능 | 1,000건 생성 ≤ 2초 |
| NF-02 | 안전한 쓰기 | DataPersistence 동일 — `os.replace()` 원자적 쓰기 |
| NF-03 | 가독성 | JSON indent=2, 한글 문자열 정상 출력 (ensure_ascii=False) |
| NF-04 | 이식성 | Python 3.11+, Windows/macOS/Linux |
| NF-05 | 테스트 커버리지 | ≥ 70% |

---

## 6. 제외 범위 (Out of Scope)

- 네트워크 API 엔드포인트
- 관계형 DB 연동 (SQLite, PostgreSQL 등)
- 인증·권한 관리
- 다중 프로세스 동시 쓰기 보호
- GUI

---

## 7. 성공 지표

1. `generate` 명령 후 JSON 파일에 지정 건수의 레코드가 정확히 존재
2. DataMonitor PoC로 생성된 JSON 파일을 즉시 모니터링 가능
3. `clear` 후 컬렉션 파일이 빈 상태(`{}`)로 초기화
