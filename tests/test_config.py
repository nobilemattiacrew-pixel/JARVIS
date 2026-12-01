import json

from jarvis.config.settings import AppSettings, SettingsManager


def test_default_settings(tmp_path):
    manager = SettingsManager(tmp_path)
    assert manager.settings.language == "it"
    assert manager.settings.theme == "dark"


def test_settings_round_trip(tmp_path):
    manager = SettingsManager(tmp_path)
    updated = AppSettings(theme="light", language="en", model="test-model")
    manager.save(updated)

    reloaded = SettingsManager(tmp_path)
    assert reloaded.settings.theme == "light"
    assert reloaded.settings.language == "en"
    assert reloaded.settings.model == "test-model"
    assert json.loads((tmp_path / "settings.json").read_text(encoding="utf-8"))["model"] == "test-model"
