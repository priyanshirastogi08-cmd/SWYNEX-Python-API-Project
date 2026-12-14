import json
import logging
import urllib.error
import urllib.parse
import urllib.request
from typing import Any
logger = logging.getLogger(__name__)
PRIMARY_API_URL = "https://open.er-api.com/v6/latest"
class ExchangeAPIError(Exception):
    """Raised when fetching or parsing exchange rates fails."""
def _request_rates(base_url: str, from_curr: str, to_curr: str, timeout: float) -> dict[str, Any]:
    encoded_base = urllib.parse.quote(from_curr)
    url = f"{base_url}/{encoded_base}"
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "SWYNEX-Currency-Converter/1.0", "Accept": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            status = getattr(response, "status", 200)
            if status != 200:
                raise ExchangeAPIError(f"Unexpected HTTP status {status} from exchange API.")
            raw_body = response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        detail = ""
        try:
            detail = exc.read().decode("utf-8", errors="replace").strip()
        except Exception:
            detail = ""
        raise ExchangeAPIError(
            f"API HTTP error {exc.code} ({exc.reason}) for {from_curr}->{to_curr}: {detail}"
        ) from exc
    except urllib.error.URLError as exc:
        raise ExchangeAPIError(f"Network error reaching exchange API: {exc.reason}") from exc
    except TimeoutError as exc:
        raise ExchangeAPIError(f"Exchange API request timed out after {timeout}s.") from exc
    except OSError as exc:
        raise ExchangeAPIError(f"I/O error during API request: {exc}") from exc
    try:
        payload = json.loads(raw_body)
    except json.JSONDecodeError as exc:
        raise ExchangeAPIError("Exchange API returned malformed JSON.") from exc

    if not isinstance(payload, dict) or payload.get("result") != "success":
        error_type = payload.get("error-type", "unknown-error") if isinstance(payload, dict) else "invalid-response"
        raise ExchangeAPIError(f"Unsupported currency or API error ({error_type}) for '{from_curr}'.")
    rates = payload.get("rates")
    if not isinstance(rates, dict) or to_curr not in rates:
        raise ExchangeAPIError(
            f"Target currency '{to_curr}' not supported for base '{from_curr}'."
        )
    try:
        rate_value = float(rates[to_curr])
    except (TypeError, ValueError) as exc:
        raise ExchangeAPIError(f"Invalid rate value for '{to_curr}': {rates[to_curr]!r}") from exc
    if rate_value <= 0:
        raise ExchangeAPIError(f"Non-positive exchange rate received: {rate_value}")
    raw_date = str(payload.get("time_last_update_utc", ""))
    rate_date = raw_date[:16].strip() if raw_date else "latest"
    return {
        "base": payload.get("base_code", from_curr),
        "target": to_curr,
        "rate": rate_value,
        "rate_date": rate_date,
    }
def fetch_conversion(
    from_curr: str,
    to_curr: str,
    amount: float,
    timeout: float = 10.0,
) -> dict[str, Any]:
    """Fetch exchange rate from public API and compute converted amount."""
    if from_curr == to_curr:
        converted = round(amount, 2)
        return {
            "from_currency": from_curr,
            "to_currency": to_curr,
            "amount": amount,
            "rate": 1.0,
            "converted_amount": converted,
            "rate_date": "same-currency",
        }
    data = _request_rates(PRIMARY_API_URL, from_curr, to_curr, timeout=timeout)
    converted = round(amount * data["rate"], 2)
    return {
        "from_currency": data["base"],
        "to_currency": data["target"],
        "amount": amount,
        "rate": data["rate"],
        "converted_amount": converted,
        "rate_date": data["rate_date"],
    }