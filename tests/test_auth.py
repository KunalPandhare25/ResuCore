def test_valid_password():
    valid, _ = validate_password("Test@123")
    assert valid


def test_short_password():
    valid, _ = validate_password("Test123")
    assert not valid