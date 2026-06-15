import pytest
from prompt_card.history import HistoryEntry, get_history, add_entry, update_entry, delete_entry, clear_history
import prompt_card.history as history_mod

def test_add_and_get_entry(tmp_path, monkeypatch):
    monkeypatch.setattr(history_mod, "HISTORY_DIR", tmp_path)
    monkeypatch.setattr(history_mod, "THUMBNAILS_DIR", tmp_path)
    entry = HistoryEntry(title="Test Image", image_path="/tmp/test.png")
    add_entry(entry)
    entries = get_history()
    assert len(entries) == 1
    assert entries[0]["title"] == "Test Image"

def test_update_entry(tmp_path, monkeypatch):
    monkeypatch.setattr(history_mod, "HISTORY_DIR", tmp_path)
    monkeypatch.setattr(history_mod, "THUMBNAILS_DIR", tmp_path)
    entry = HistoryEntry(title="Original")
    add_entry(entry)
    update_entry(entry.id, {"title": "Updated", "status": "success"})
    entries = get_history()
    assert entries[0]["title"] == "Updated"
    assert entries[0]["status"] == "success"

def test_delete_entry(tmp_path, monkeypatch):
    monkeypatch.setattr(history_mod, "HISTORY_DIR", tmp_path)
    monkeypatch.setattr(history_mod, "THUMBNAILS_DIR", tmp_path)
    entry = HistoryEntry(title="To Delete")
    add_entry(entry)
    assert len(get_history()) == 1
    delete_entry(entry.id)
    assert len(get_history()) == 0

def test_clear_history(tmp_path, monkeypatch):
    monkeypatch.setattr(history_mod, "HISTORY_DIR", tmp_path)
    monkeypatch.setattr(history_mod, "THUMBNAILS_DIR", tmp_path)
    add_entry(HistoryEntry(title="A"))
    add_entry(HistoryEntry(title="B"))
    clear_history()
    assert len(get_history()) == 0
