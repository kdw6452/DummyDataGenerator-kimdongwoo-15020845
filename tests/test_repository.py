import pytest

from dummygen.exceptions import RecordNotFoundError
from dummygen.repository import JsonRepository


@pytest.fixture
def repo(tmp_path):
    return JsonRepository("test_col", str(tmp_path))


def test_create_returns_record_with_id(repo):
    r = repo.create({"name": "홍길동"})
    assert "id" in r
    assert r["name"] == "홍길동"


def test_create_sets_timestamps(repo):
    r = repo.create({"name": "테스트"})
    assert "created_at" in r
    assert "updated_at" in r


def test_read_returns_created_record(repo):
    created = repo.create({"name": "김철수"})
    found = repo.read(created["id"])
    assert found["name"] == "김철수"


def test_read_missing_raises(repo):
    with pytest.raises(RecordNotFoundError):
        repo.read("00000000-0000-0000-0000-000000000000")


def test_read_all_returns_list(repo):
    repo.create({"name": "A"})
    repo.create({"name": "B"})
    all_records = repo.read_all()
    assert len(all_records) == 2


def test_update_changes_field(repo):
    r = repo.create({"name": "원래이름"})
    updated = repo.update(r["id"], {"name": "새이름"})
    assert updated["name"] == "새이름"


def test_update_preserves_id_and_created_at(repo):
    r = repo.create({"name": "불변테스트"})
    repo.update(r["id"], {"id": "fake-id", "created_at": "1970-01-01"})
    found = repo.read(r["id"])
    assert found["id"] == r["id"]
    assert found["created_at"] == r["created_at"]


def test_update_missing_raises(repo):
    with pytest.raises(RecordNotFoundError):
        repo.update("00000000-0000-0000-0000-000000000000", {"name": "x"})


def test_delete_removes_record(repo):
    r = repo.create({"name": "삭제대상"})
    repo.delete(r["id"])
    with pytest.raises(RecordNotFoundError):
        repo.read(r["id"])


def test_delete_missing_raises(repo):
    with pytest.raises(RecordNotFoundError):
        repo.delete("00000000-0000-0000-0000-000000000000")


def test_clear_empties_collection(repo):
    repo.create({"name": "A"})
    repo.create({"name": "B"})
    repo.clear()
    assert repo.read_all() == []


def test_persistence_survives_reload(tmp_path):
    repo1 = JsonRepository("persist_test", str(tmp_path))
    r = repo1.create({"name": "영속성테스트"})
    repo2 = JsonRepository("persist_test", str(tmp_path))
    found = repo2.read(r["id"])
    assert found["name"] == "영속성테스트"
