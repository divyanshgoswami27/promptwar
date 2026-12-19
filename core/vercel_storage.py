"""Private Vercel Blob persistence for the single YearLens administrator."""

from __future__ import annotations

import json
import os
import re
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

ADMIN_SCOPE = "users/admin"
INDEX_PATH = f"{ADMIN_SCOPE}/index.json"
KINDS = {"uploads", "analyses", "plans", "reports"}


class StorageUnavailable(RuntimeError):
    pass


def storage_configured(env=None) -> bool:
    values = env if env is not None else os.environ
    return bool(values.get("BLOB_READ_WRITE_TOKEN") or (values.get("VERCEL_OIDC_TOKEN") and values.get("BLOB_STORE_ID")))


def _blob():
    if not storage_configured():
        raise StorageUnavailable("Private Vercel Blob storage is not configured.")
    try:
        from vercel.blob import sync as blob
    except ImportError as exc:
        raise StorageUnavailable("The Vercel Blob SDK is not installed.") from exc
    return blob


def _safe_id(value: str | None) -> str:
    candidate = value or uuid4().hex
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,80}", candidate):
        raise ValueError("Invalid saved-item identifier.")
    return candidate


def _read_index(client) -> dict[str, list[dict[str, Any]]]:
    try:
        result = client.get_blob(INDEX_PATH, access="private")
    except Exception as exc:
        if getattr(exc, "status_code", None) == 404 or getattr(exc, "code", None) == "blob_not_found":
            return {kind: [] for kind in KINDS}
        raise StorageUnavailable("Could not read private storage metadata.") from exc
    if result is None:
        return {kind: [] for kind in KINDS}
    try:
        data = json.loads(result.body.decode("utf-8"))
        if not isinstance(data, dict):
            raise ValueError("metadata root is not an object")
        return {kind: data.get(kind, []) if isinstance(data.get(kind, []), list) else [] for kind in KINDS}
    except (UnicodeDecodeError, ValueError, TypeError) as exc:
        raise StorageUnavailable("Saved storage metadata is invalid.") from exc


def _write_index(client, index: dict[str, list[dict[str, Any]]]) -> None:
    client.put_blob(
        INDEX_PATH,
        json.dumps(index, ensure_ascii=False, separators=(",", ":")).encode("utf-8"),
        access="private",
        content_type="application/json",
        allow_overwrite=True,
    )


def _put_document(kind: str, item_id: str | None, data: Any, metadata: dict[str, Any] | None = None) -> str:
    if kind not in KINDS:
        raise ValueError("Unsupported stored item type.")
    key = _safe_id(item_id)
    path = f"{ADMIN_SCOPE}/{kind}/{key}.json"
    client = _blob()
    body = json.dumps(data, ensure_ascii=False, separators=(",", ":"), default=str).encode("utf-8")
    try:
        client.put_blob(path, body, access="private", content_type="application/json", allow_overwrite=True)
        index = _read_index(client)
        rows = [row for row in index[kind] if row.get("id") != key]
        rows.append({"id": key, "path": path, "created_at": datetime.now(timezone.utc).isoformat(), **(metadata or {})})
        index[kind] = rows
        _write_index(client, index)
    except Exception as exc:
        if isinstance(exc, (StorageUnavailable, ValueError)):
            raise
        raise StorageUnavailable(f"Could not save {kind[:-1]} to private storage.") from exc
    return key


def _get_document(kind: str, item_id: str) -> Any:
    key = _safe_id(item_id)
    client = _blob()
    index = _read_index(client)
    row = next((r for r in index[kind] if r.get("id") == key), None)
    if not row or not isinstance(row.get("path"), str) or not row["path"].startswith(f"{ADMIN_SCOPE}/{kind}/"):
        raise KeyError("Saved item not found.")
    try:
        result = client.get_blob(row["path"], access="private")
        return json.loads(result.body.decode("utf-8"))
    except Exception as exc:
        if isinstance(exc, (KeyError, StorageUnavailable)):
            raise
        raise StorageUnavailable(f"Could not retrieve saved {kind[:-1]}.") from exc


def list_saved(kind: str) -> list[dict[str, Any]]:
    if kind not in KINDS:
        raise ValueError("Unsupported stored item type.")
    return list(_read_index(_blob())[kind])


def save_upload(filename: str, content: bytes, content_type: str, upload_id: str | None = None) -> str:
    key = _safe_id(upload_id)
    safe_name = re.sub(r"[^A-Za-z0-9._-]+", "_", filename).strip("._") or "upload"
    path = f"{ADMIN_SCOPE}/uploads/{key}/{safe_name}"
    client = _blob()
    try:
        result = client.put_blob(path, content, access="private", content_type=content_type or "application/octet-stream", allow_overwrite=True)
        index = _read_index(client)
        index["uploads"] = [row for row in index["uploads"] if row.get("id") != key]
        index["uploads"].append({"id": key, "path": path, "filename": filename, "content_type": content_type, "size": len(content), "url": getattr(result, "url", ""), "created_at": datetime.now(timezone.utc).isoformat()})
        _write_index(client, index)
    except Exception as exc:
        if isinstance(exc, StorageUnavailable):
            raise
        raise StorageUnavailable("Could not save the uploaded file to private storage.") from exc
    return key


def download_upload(upload_id: str) -> tuple[dict[str, Any], bytes]:
    key = _safe_id(upload_id)
    client = _blob()
    index = _read_index(client)
    row = next((r for r in index["uploads"] if r.get("id") == key), None)
    if not row or not isinstance(row.get("path"), str) or not row["path"].startswith(f"{ADMIN_SCOPE}/uploads/{key}/"):
        raise KeyError("Saved upload not found.")
    try:
        result = client.get_blob(row["path"], access="private")
        return row, result.body
    except Exception as exc:
        raise StorageUnavailable("Could not retrieve the saved upload.") from exc


def delete_saved(kind: str, item_id: str) -> None:
    if kind not in KINDS:
        raise ValueError("Unsupported stored item type.")
    key = _safe_id(item_id)
    client = _blob()
    index = _read_index(client)
    row = next((r for r in index[kind] if r.get("id") == key), None)
    if not row:
        return
    expected_prefix = f"{ADMIN_SCOPE}/{kind}/{key}"
    path = row.get("path")
    if not isinstance(path, str) or not path.startswith(expected_prefix):
        raise StorageUnavailable("Refusing to delete a path outside the admin storage scope.")
    try:
        client.delete_blob(path)
        index[kind] = [item for item in index[kind] if item.get("id") != key]
        _write_index(client, index)
    except Exception as exc:
        raise StorageUnavailable("Could not delete the saved item.") from exc


def delete_all_admin_data() -> None:
    client = _blob()
    index = _read_index(client)
    for kind, rows in index.items():
        for row in rows:
            path = row.get("path")
            if isinstance(path, str) and path.startswith(f"{ADMIN_SCOPE}/{kind}/"):
                try:
                    client.delete_blob(path)
                except Exception as exc:
                    raise StorageUnavailable("Could not delete all saved admin data.") from exc
    try:
        client.delete_blob(INDEX_PATH)
    except Exception as exc:
        if getattr(exc, "status_code", None) != 404:
            raise StorageUnavailable("Could not remove saved storage metadata.") from exc


def save_analysis(data: dict[str, Any], analysis_id: str | None = None) -> str:
    return _put_document("analyses", analysis_id, data, {"label": "Year review"})


def load_analysis(analysis_id: str) -> Any:
    return _get_document("analyses", analysis_id)


def save_plan(plan: str, plan_id: str | None = None) -> str:
    return _put_document("plans", plan_id, {"plan": plan}, {"label": "Next-year plan"})


def load_plan(plan_id: str) -> Any:
    return _get_document("plans", plan_id)


def save_report(report_html: str, report_id: str | None = None) -> str:
    return _put_document("reports", report_id, {"html": report_html}, {"label": "Year review report"})


def load_report(report_id: str) -> Any:
    return _get_document("reports", report_id)
