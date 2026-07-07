from src.normalizer.validator import validate_isin, validate_amount, validate_name, check_duplicates


class TestValidateISIN:

    def test_valid_isin(self):
        valid, msg = validate_isin("IE00B5456744")
        assert valid, f"ISIN válido debería pasar: {msg}"

    def test_valid_isin_apple(self):
        valid, msg = validate_isin("US0378331005")
        assert valid, f"ISIN Apple debería pasar: {msg}"

    def test_invalid_too_short(self):
        valid, msg = validate_isin("IE00")
        assert not valid
        assert "12 caracteres" in msg

    def test_invalid_too_long(self):
        valid, msg = validate_isin("IE00B5456744X")
        assert not valid
        assert "12 caracteres" in msg

    def test_invalid_does_not_start_with_letters(self):
        valid, msg = validate_isin("1200B5456744")
        assert not valid
        assert "2 letras" in msg

    def test_invalid_none(self):
        valid, msg = validate_isin(None)
        assert not valid
        assert "obligatorio" in msg

    def test_invalid_empty(self):
        valid, msg = validate_isin("")
        assert not valid
        assert "obligatorio" in msg

    def test_isin_case_insensitive(self):
        valid, msg = validate_isin("ie00b5456744")
        assert valid


class TestValidateAmount:

    def test_valid_amount(self):
        valid, msg = validate_amount(10000.0)
        assert valid

    def test_valid_amount_int(self):
        valid, msg = validate_amount(5000)
        assert valid

    def test_invalid_zero(self):
        valid, msg = validate_amount(0)
        assert not valid
        assert "mayor que 0" in msg

    def test_invalid_negative(self):
        valid, msg = validate_amount(-100)
        assert not valid
        assert "mayor que 0" in msg

    def test_invalid_string(self):
        valid, msg = validate_amount("not_a_number")
        assert not valid
        assert "numérico" in msg


class TestValidateName:

    def test_valid_name(self):
        valid, msg = validate_name("Vanguard S&P500")
        assert valid

    def test_invalid_empty(self):
        valid, msg = validate_name("")
        assert not valid
        assert "obligatorio" in msg

    def test_invalid_whitespace(self):
        valid, msg = validate_name("   ")
        assert not valid

    def test_invalid_none(self):
        valid, msg = validate_name(None)
        assert not valid


class TestCheckDuplicates:

    def test_no_duplicates(self):
        funds = [
            {"isin": "IE00B5456744"},
            {"isin": "LU0996178371"},
        ]
        warnings = check_duplicates(funds)
        assert len(warnings) == 0

    def test_with_duplicates(self):
        funds = [
            {"isin": "IE00B5456744"},
            {"isin": "IE00B5456744"},
        ]
        warnings = check_duplicates(funds)
        assert len(warnings) == 1
        assert "duplicado" in warnings[0]
        assert funds[1].get("_duplicate") is True

    def test_multiple_duplicates(self):
        funds = [
            {"isin": "A"},
            {"isin": "A"},
            {"isin": "B"},
            {"isin": "B"},
        ]
        warnings = check_duplicates(funds)
        assert len(warnings) == 2
