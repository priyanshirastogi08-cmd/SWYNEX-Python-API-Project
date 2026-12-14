import argparse
import logging
import sys
from pathlib import Path
from exchange_client import ExchangeAPIError, fetch_conversion
from logger_store import log_conversion
from validator import ValidationError, validate_amount, validate_currency_code
def setup_logging(log_file: Path | None) -> None:
    handlers: list[logging.Handler] = [logging.StreamHandler(sys.stdout)]
    if log_file:
        log_file.parent.mkdir(parents=True, exist_ok=True)
        handlers.append(logging.FileHandler(log_file, encoding="utf-8"))
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=handlers,
    )
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Convert currencies using a public exchange-rate API and log conversions."
    )
    parser.add_argument("amount", type=float, help="Amount to convert (must be > 0).")
    parser.add_argument("from_currency", type=str, help="Source 3-letter currency code (e.g., USD).")
    parser.add_argument("to_currency", type=str, help="Target 3-letter currency code (e.g., EUR).")
    parser.add_argument(
        "--history-file",
        type=Path,
        default=Path("history/conversion_history.csv"),
        help="CSV path to log conversion history (default: history/conversion_history.csv).",
    )
    parser.add_argument(
        "--log-file",
        type=Path,
        default=Path("history/api_client.log"),
        help="Execution log file path (default: history/api_client.log).",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=10.0,
        help="HTTP request timeout in seconds (default: 10.0).",
    )
    return parser
def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    setup_logging(args.log_file)
    try:
        amount = validate_amount(args.amount)
        from_curr = validate_currency_code(args.from_currency, "Source")
        to_curr = validate_currency_code(args.to_currency, "Target")
        result = fetch_conversion(from_curr, to_curr, amount, timeout=args.timeout)
        saved_path = log_conversion(result, args.history_file)
        print(
            f"{result['amount']:.2f} {result['from_currency']} = "
            f"{result['converted_amount']:.2f} {result['to_currency']} "
            f"(rate: {result['rate']}, date: {result['rate_date']})"
        )
        logging.info("Logged conversion to %s", saved_path)
        return 0
    except ValidationError as exc:
        logging.error("Input validation failed: %s", exc)
        return 1
    except ExchangeAPIError as exc:
        logging.error("API request failed: %s", exc)
        return 1
    except Exception as exc:
        logging.exception("Unexpected error: %s", exc)
        return 1
if __name__ == "__main__":
    raise SystemExit(main())