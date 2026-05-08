import json
import os
import uuid
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from pathlib import Path

from .exceptions import RecordNotFoundError


class BaseRepository(ABC):
    @abstractmethod
    def create(self, data: dict) -> dict: ...

    @abstractmethod
    def read(self, record_id: str) -> dict: ...

    @abstractmethod
    def read_all(self) -> list[dict]: ...

    @abstractmethod
    def update(self, record_id: str, data: dict) -> dict: ...

    @abstractmethod
    def delete(self, record_id: str) -> None: ...

    @abstractmethod
    def clear(self) -> None: ...


class JsonRepository(BaseRepository):
    def __init__(self, collection: str, data_dir: str = "data") -> None:
        self._path = Path(data_dir) / f"{collection}.json"
        self._path.parent.mkdir(parents=True, exist_ok=True)

    def create(self, data: dict) -> dict:
        records = self._load()
        now = datetime.now(timezone.utc).isoformat()
        record = {**data}
        record.setdefault("id", str(uuid.uuid4()))
        record.setdefault("created_at", now)
        record.setdefault("updated_at", now)
        records[record["id"]] = record
        self._save(records)
        return record

    def read(self, record_id: str) -> dict:
        records = self._load()
        if record_id not in records:
            raise RecordNotFoundError(record_id)
        return records[record_id]

    def read_all(self) -> list[dict]:
        return list(self._load().values())

    def update(self, record_id: str, data: dict) -> dict:
        records = self._load()
        if record_id not in records:
            raise RecordNotFoundError(record_id)
        record = records[record_id]
        for key, value in data.items():
            if key not in ("id", "created_at"):
                record[key] = value
        record["updated_at"] = datetime.now(timezone.utc).isoformat()
        self._save(records)
        return record

    def delete(self, record_id: str) -> None:
        records = self._load()
        if record_id not in records:
            raise RecordNotFoundError(record_id)
        del records[record_id]
        self._save(records)

    def clear(self) -> None:
        self._save({})

    def _load(self) -> dict:
        if not self._path.exists():
            return {}
        return json.loads(self._path.read_text(encoding="utf-8"))

    def _save(self, records: dict) -> None:
        tmp = self._path.with_suffix(".tmp")
        tmp.write_text(
            json.dumps(records, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        os.replace(tmp, self._path)
