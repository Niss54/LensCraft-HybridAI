"""Tests for deployment runtime defaults such as Railway and Render external URLs."""

from app.config import Settings


def test_render_external_url_derives_public_callbacks():
    cfg = Settings(_env_file=None, render_external_url="https://lenscraft.onrender.com/")
    assert cfg.frontend_origin == "https://lenscraft.onrender.com"
    assert cfg.oauth_redirect_uri == "https://lenscraft.onrender.com/auth/callback"
    assert cfg.drive_webhook_url == "https://lenscraft.onrender.com/drive/notify"
    assert cfg.session_https_only is True


def test_railway_public_domain_derives_public_callbacks():
    cfg = Settings(
        _env_file=None,
        railway_public_domain="lenscraft-hybridai.up.railway.app",
        railway_volume_mount_path="/data",
    )
    assert cfg.frontend_origin == "https://lenscraft-hybridai.up.railway.app"
    assert cfg.oauth_redirect_uri == "https://lenscraft-hybridai.up.railway.app/auth/callback"
    assert cfg.drive_webhook_url == "https://lenscraft-hybridai.up.railway.app/drive/notify"
    assert cfg.session_https_only is True
    assert cfg.blob_root == "/data/blobs"


def test_explicit_origins_override_hosting_defaults():
    cfg = Settings(
        _env_file=None,
        railway_public_domain="lenscraft.up.railway.app",
        railway_volume_mount_path="/data",
        blob_root="/custom/blobs",
        frontend_origin="https://custom.example.com",
        session_https_only=False,
    )
    assert cfg.frontend_origin == "https://custom.example.com"
    assert cfg.oauth_redirect_uri == "https://lenscraft.up.railway.app/auth/callback"
    assert cfg.session_https_only is False
    assert cfg.blob_root == "/custom/blobs"


def test_local_token_store_tracks_blob_root(monkeypatch, tmp_path):
    from pathlib import Path

    from app.config import settings
    from app.infra.secrets import LocalTokenStore

    target_root = tmp_path / "persisted_blobs"
    monkeypatch.setattr(settings, "blob_root", str(target_root))
    tokens = LocalTokenStore()
    assert tokens.root == Path(target_root) / "tokens"


async def test_local_blob_store_rejects_path_traversal(tmp_path):
    import pytest

    from app.infra.storage import LocalBlobStore

    store = LocalBlobStore(tmp_path / "blobs")
    with pytest.raises(ValueError, match="unsafe blob path"):
        await store.read("../../etc/passwd")
