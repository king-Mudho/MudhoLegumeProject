from Backend.settings import env, env_bool


def test_empty_env_value_falls_back_to_default(monkeypatch):
    # .env.example ships keys with empty values; they must mean "not set".
    monkeypatch.setenv("LD_TEST_VALUE", "")
    assert env("LD_TEST_VALUE", "fallback") == "fallback"
    monkeypatch.setenv("LD_TEST_VALUE", "   ")
    assert env("LD_TEST_VALUE", "fallback") == "fallback"
    monkeypatch.setenv("LD_TEST_VALUE", "set")
    assert env("LD_TEST_VALUE", "fallback") == "set"


def test_env_bool(monkeypatch):
    monkeypatch.setenv("LD_TEST_FLAG", "1")
    assert env_bool("LD_TEST_FLAG") is True
    monkeypatch.setenv("LD_TEST_FLAG", "off")
    assert env_bool("LD_TEST_FLAG", True) is False
