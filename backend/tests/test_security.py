from app.core.security import hash_password, verify_password


def test_hash_password():
    password = "DailyStride-test-123!"

    stored_hash = hash_password(password)

    assert stored_hash != password
    assert verify_password(password, stored_hash) is True
    assert verify_password("wrong-password", stored_hash) is False