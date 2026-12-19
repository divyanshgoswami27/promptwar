from core.admin_auth import authenticate, credentials_ready, session_valid


def test_admin_auth_uses_configured_credentials_and_rejects_short_password():
    env = {"ADMIN_USERNAME": "admin", "ADMIN_PASSWORD": "a-strong-test-password"}
    assert credentials_ready(env)
    assert authenticate("admin", "a-strong-test-password", env)
    assert not authenticate("admin", "wrong-password", env)
    assert not authenticate("other", "a-strong-test-password", env)
    assert not credentials_ready({"ADMIN_USERNAME": "admin", "ADMIN_PASSWORD": "admin"})


def test_admin_session_expires_at_eight_hours_and_rejects_future_timestamp():
    login_at = 1000.0
    assert session_valid({"login_at": login_at}, now=login_at + 1)
    assert not session_valid({"login_at": login_at}, now=login_at + 8 * 60 * 60)
    assert not session_valid({"login_at": login_at}, now=login_at - 1)
    assert not session_valid({"login_at": "1000"}, now=login_at)
