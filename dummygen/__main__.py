import argparse
import sys

from rich.console import Console
from rich.progress import Progress
from rich.table import Table

from .config import GeneratorConfig
from .generator import DummyGenerator
from .repository import JsonRepository
from .schema.loader import list_schemas, load_schema
from .seeder import SCENARIOS, Seeder

console = Console()


def cmd_generate(args: argparse.Namespace) -> None:
    schema = load_schema(args.schema, args.schema_dir)
    config = GeneratorConfig(
        schema_name=args.schema,
        count=args.count,
        output_dir=args.output,
        seed=args.seed,
    )
    gen = DummyGenerator(config)
    repo = JsonRepository(schema.collection, args.output)

    with Progress(console=console) as progress:
        task = progress.add_task(f"[green]생성 중: {args.schema}", total=args.count)
        records = gen.generate(schema)
        for record in records:
            repo.create(record)
            progress.advance(task)

    console.print(f"[bold green]완료:[/] {args.count}건 → {args.output}/{schema.collection}.json")


def cmd_seed(args: argparse.Namespace) -> None:
    seeder = Seeder(output_dir=args.output)
    results = seeder.run(args.scenario)
    for schema_name, count in results.items():
        console.print(f"  [green]✓[/] {schema_name}: {count}건")
    console.print("[bold green]시드 완료[/]")


def cmd_clear(args: argparse.Namespace) -> None:
    if not args.confirm:
        answer = input(f"'{args.collection}' 컬렉션을 초기화하시겠습니까? (yes/no): ")
        if answer.strip().lower() != "yes":
            console.print("[yellow]취소됨[/]")
            return
    repo = JsonRepository(args.collection, args.output)
    repo.clear()
    console.print(f"[bold green]완료:[/] '{args.collection}' 초기화됨")


def cmd_list_schemas(args: argparse.Namespace) -> None:
    schemas = list_schemas(args.schema_dir)
    table = Table(title="사용 가능한 스키마")
    table.add_column("이름", style="cyan")
    table.add_column("구분")
    from .schema.builtin import BUILTIN_SCHEMAS
    for name in schemas:
        kind = "내장" if name in BUILTIN_SCHEMAS else "커스텀"
        table.add_row(name, kind)
    console.print(table)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="dummygen", description="더미 데이터 생성 도구")
    parser.add_argument("--output", default="data", help="JSON DB 출력 디렉토리 (기본: data)")
    parser.add_argument("--schema-dir", nargs="*", default=[], dest="schema_dir",
                        help="커스텀 스키마 디렉토리")

    sub = parser.add_subparsers(dest="command", required=True)

    gen = sub.add_parser("generate", help="더미 데이터 생성")
    gen.add_argument("--schema", required=True, help="스키마 이름")
    gen.add_argument("--count", type=int, required=True, help="생성 건수")
    gen.add_argument("--seed", type=int, default=None, help="난수 시드 (재현용)")

    seed = sub.add_parser("seed", help="시나리오 데이터셋 삽입")
    seed.add_argument("--scenario", required=True, choices=list(SCENARIOS.keys()),
                      help="시나리오 이름")

    clr = sub.add_parser("clear", help="컬렉션 초기화")
    clr.add_argument("--collection", required=True, help="컬렉션 이름")
    clr.add_argument("--confirm", action="store_true", help="확인 프롬프트 생략")

    sub.add_parser("list-schemas", help="사용 가능한 스키마 목록")

    return parser


def main() -> None:
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8")

    parser = build_parser()
    args = parser.parse_args()

    dispatch = {
        "generate": cmd_generate,
        "seed": cmd_seed,
        "clear": cmd_clear,
        "list-schemas": cmd_list_schemas,
    }
    dispatch[args.command](args)


if __name__ == "__main__":
    main()
