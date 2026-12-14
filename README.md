# Currency & Exchange Rate Converter + Rate Logger

A modular Python CLI application that consumes a public currency exchange-rate REST API (`open.er-api.com`), validates user inputs, handles network and API errors gracefully, and logs conversion history to CSV.

---

## Features

- **Public REST API Integration:** Fetches live exchange rates across 160+ world currencies (including `OMR`, `INR`, `USD`, `EUR`, `GBP`, and `AED`) with zero API key setup.
- **Strict Input Validation:** Validates 3-letter ISO currency codes (`^[A-Z]{3}$`) and ensures conversion amounts are finite, positive numbers greater than zero.
- **Resilient Error Handling:** Catches HTTP status errors, network/DNS failures, timeouts, unsupported currency responses, and malformed JSON payloads with structured logging and clean exit codes.
- **Conversion History Logging:** Appends timestamped conversion records, reference dates, and exchange rates to `history/conversion_history.csv`.
- **Zero External Dependencies:** Built purely with Python's standard library (`urllib`, `json`, `argparse`, `csv`, `logging`, `pathlib`, `re`).

---

## Project Structure

```text
SWYNEX-Python-API-Project/
├── main.py              # CLI entry point (argparse), logging setup, and workflow orchestration
├── validator.py         # Currency code and positive amount validation
├── exchange_client.py   # Public API client, JSON parsing, and error handling
├── logger_store.py      # CSV conversion history writer
└── README.md            # Project documentation and usage guide
```
## Author

**Priyanshi Rastogi**  
B.Tech in Computer Science and Engineering, IIIT Pune  
- GitHub: [@priyanshirastogi08-cmd](https://github.com/priyanshirastogi08-cmd)
