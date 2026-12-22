"""
    Tests of the loader of the tests' configuration.
"""
from pathlib import Path

from .config import load_config


def test_the_default_file_is_used_without_a_local_one(tmp_path: Path) -> None:
    (tmp_path / "test.default.ini").write_text("[solscan]\napi_v1_key = from-default\n")

    assert load_config(path = str(tmp_path)).solscan.api_v1_key == "from-default"


def test_a_local_file_wins_over_the_default(tmp_path: Path) -> None:
    (tmp_path / "test.default.ini").write_text("[solscan]\napi_v1_key = from-default\n")
    (tmp_path / "test.ini").write_text("[solscan]\napi_v1_key = mine\n")

    assert load_config(path = str(tmp_path)).solscan.api_v1_key == "mine"


def test_without_any_file_the_responses_are_mocked(tmp_path: Path) -> None:
    config = load_config(path = str(tmp_path))

    assert config.mock_response is True
    assert config.solscan.api_v1_key is None
