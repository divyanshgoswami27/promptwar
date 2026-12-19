from types import SimpleNamespace

import pytest

from core import vercel_storage as storage


class FakeBlob:
    def __init__(self):
        self.items = {}

    def put_blob(self, pathname, body, **kwargs):
        self.items[pathname] = body
        return SimpleNamespace(pathname=pathname, url=f"https://private.invalid/{pathname}")

    def get_blob(self, pathname, **kwargs):
        body = self.items.get(pathname)
        return None if body is None else SimpleNamespace(body=body)

    def delete_blob(self, pathname):
        self.items.pop(pathname, None)


@pytest.fixture
def fake_blob(monkeypatch):
    client = FakeBlob()
    monkeypatch.setattr(storage, "_blob", lambda: client)
    return client


def test_storage_is_optional_without_a_blob_credential():
    assert not storage.storage_configured({})
    with pytest.raises(storage.StorageUnavailable, match="not configured"):
        storage._blob()


def test_upload_and_analysis_round_trip_stay_in_admin_namespace(fake_blob):
    upload_id = storage.save_upload("journal.txt", b"synthetic journal", "text/plain", "sample_upload")
    metadata, contents = storage.download_upload(upload_id)
    assert metadata["filename"] == "journal.txt"
    assert contents == b"synthetic journal"
    assert metadata["path"].startswith("users/admin/uploads/sample_upload/")

    analysis_id = storage.save_analysis({"records": [{"text": "synthetic evidence"}], "plan": None}, "sample_analysis")
    assert storage.load_analysis(analysis_id)["records"][0]["text"] == "synthetic evidence"
    assert storage.list_saved("analyses")[0]["id"] == analysis_id


def test_saved_plan_report_and_delete_operations(fake_blob):
    plan_id = storage.save_plan("A complete synthetic plan.", "sample_plan")
    report_id = storage.save_report("<html>synthetic</html>", "sample_report")
    assert storage.load_plan(plan_id)["plan"].startswith("A complete")
    assert storage.load_report(report_id)["html"].startswith("<html>")

    storage.delete_saved("plans", plan_id)
    assert storage.list_saved("plans") == []
    storage.delete_all_admin_data()
    assert fake_blob.items == {}


def test_invalid_item_id_cannot_escape_admin_path(fake_blob):
    with pytest.raises(ValueError, match="Invalid saved-item"):
        storage.load_plan("../other-user/plan")
