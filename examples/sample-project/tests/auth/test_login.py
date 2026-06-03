from src.auth.login import AuthenticationError, login


def test_login_validates_email_and_password_before_creating_session():
    session = login("user@example.com", "correct-password")

    assert session["session"] == "sample-session"


def test_invalid_credentials_return_authentication_error():
    try:
        login("invalid-email", "correct-password")
    except AuthenticationError:
        return

    raise AssertionError("Expected authentication error")
