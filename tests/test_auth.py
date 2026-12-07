from utils.validators import validate_password


# Test valid password
def test_valid_password():

    valid, _ = validate_password("Test@123")

    assert valid is True


# Test short password
def test_short_password():

    valid, _ = validate_password("T@12")

    assert valid is False