"""전체 흐름 시연 스크립트."""
import sys

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

from dummygen.config import GeneratorConfig
from dummygen.generator import DummyGenerator
from dummygen.repository import JsonRepository
from dummygen.schema.loader import load_schema
from dummygen.seeder import Seeder

OUTPUT_DIR = "data"


def section(title: str) -> None:
    print(f"\n{'=' * 50}")
    print(f"  {title}")
    print('=' * 50)


def main() -> None:
    # 1. user 5건 생성
    section("1. user 5건 생성")
    schema = load_schema("user")
    config = GeneratorConfig(schema_name="user", count=5, output_dir=OUTPUT_DIR, seed=42)
    gen = DummyGenerator(config)
    repo = JsonRepository(schema.collection, OUTPUT_DIR)
    repo.clear()

    records = gen.generate(schema)
    created = [repo.create(r) for r in records]
    for r in created:
        print(f"  생성됨: {r['id'][:8]}... | {r['name']} | {r['email']}")

    # 2. 전체 조회
    section("2. 전체 조회")
    all_records = repo.read_all()
    print(f"  총 {len(all_records)}건")

    # 3. 단건 조회
    section("3. 단건 조회")
    first_id = created[0]["id"]
    found = repo.read(first_id)
    print(f"  ID: {found['id']}")
    print(f"  이름: {found['name']}")

    # 4. 업데이트
    section("4. 업데이트")
    updated = repo.update(first_id, {"name": "홍길동(수정)"})
    print(f"  수정 후 이름: {updated['name']}")

    # 5. 삭제
    section("5. 삭제")
    repo.delete(first_id)
    print(f"  삭제 후 총 {len(repo.read_all())}건")

    # 6. basic 시드
    section("6. basic 시나리오 시드")
    seeder = Seeder(output_dir=OUTPUT_DIR)
    results = seeder.run("basic")
    for name, count in results.items():
        print(f"  {name}: {count}건 삽입")

    print("\n완료.\n")


if __name__ == "__main__":
    main()
