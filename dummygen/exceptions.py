class RecordNotFoundError(Exception):
    """지정한 ID의 레코드가 존재하지 않을 때 발생."""


class SchemaNotFoundError(Exception):
    """지정한 이름의 스키마가 존재하지 않을 때 발생."""


class SchemaParseError(Exception):
    """스키마 파일 파싱에 실패했을 때 발생."""
