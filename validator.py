import re
CURRENCY_CODE_PATTERN = re.compile(r"^[A-Z]{3}$")
class ValidationError(Exception):
    """Raised when CLI or conversion inputs are invalid."""
def validate_currency_code(code: str, label: str = "Currency") -> str:
    """Validate and normalize a 3-letter ISO currency code like USD, EUR, or INR."""
    if not code or not code.strip():
        raise ValidationError(f"{label} code cannot be empty.")
    normalized = code.strip().upper()
    if not CURRENCY_CODE_PATTERN.match(normalized):
        raise ValidationError(
            f"Invalid {label.lower()} currency code '{code}'. Expected a 3-letter code (e.g., USD, EUR, GBP)."
        )
    return normalized
def validate_amount(amount: float) -> float:
    """Ensure the conversion amount is finite and strictly greater than zero."""
    if amount <= 0 or amount != amount or amount == float("inf"):
        raise ValidationError(f"Amount must be a positive number greater than 0. Got: {amount}")
    return round(float(amount), 4)