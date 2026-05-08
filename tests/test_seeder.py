import pytest

from dummygen.seeder import SCENARIOS, Seeder


def test_basic_scenario_creates_all_schemas(tmp_path):
    seeder = Seeder(output_dir=str(tmp_path))
    results = seeder.run("basic")
    assert set(results.keys()) == {"user", "product", "order"}
    assert results["user"] == SCENARIOS["basic"]["user"]
    assert results["product"] == SCENARIOS["basic"]["product"]
    assert results["order"] == SCENARIOS["basic"]["order"]


def test_basic_scenario_writes_json_files(tmp_path):
    seeder = Seeder(output_dir=str(tmp_path))
    seeder.run("basic")
    assert (tmp_path / "users.json").exists()
    assert (tmp_path / "products.json").exists()
    assert (tmp_path / "orders.json").exists()


def test_unknown_scenario_raises(tmp_path):
    seeder = Seeder(output_dir=str(tmp_path))
    with pytest.raises(ValueError, match="알 수 없는 시나리오"):
        seeder.run("nonexistent")


def test_scenarios_dict_has_required_keys():
    for scenario_name, plan in SCENARIOS.items():
        assert "user" in plan
        assert "product" in plan
        assert "order" in plan
