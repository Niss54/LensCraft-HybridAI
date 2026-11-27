"""Tests for deployment runtime defaults such as Render external URLs."""

from app.config import Settings


def test_render_external_url_derives_public_callbacks():
    cfg = Settings(_env_file=None, render_external_url="https://lenscraft.onrender.com/")
    assert cfg.frontend_origin == "https://lenscraft.onrender.com"
    assert cfg.oauth_redirect_uri == "https://lenscraft.onrender.com/auth/callback"
    assert cfg.drive_webhook_url == "https://lenscraft.onrender.com/drive/notify"
    assert cfg.session_https_only is True


def test_explicit_origins_override_render_external_url():
    cfg = Settings(
        _env_file=None,
        render_external_url="https://lenscraft.onrender.com",
        frontend_origin="https://custom.example.com",
        session_https_only=False,
    )
    assert cfg.frontend_origin == "https://custom.example.com"
    assert cfg.oauth_redirect_uri == "https://lenscraft.onrender.com/auth/callback"
    assert cfg.session_https_only is False
