# Random Anime Quote Fetcher

Fetches a random anime quote from live APIs and prints it in a clean format.

## Setup

```powershell
python -m pip install -r requirements.txt
```

## Run

```powershell
python quote_fetcher.py
```

Example output:

```text
"Believe in the me that believes in you!" - Kamina (Gurren Lagann) [yurippe]
```

## Provider Order

1. `https://yurippe.vercel.app/api/quotes?random=1`
2. `https://api.animechan.io/v1/quotes/random`
3. Local cache fallback: `quote_cache.json`

## Notes

- The script retries transient failures with exponential backoff.
- `yurippe.vercel.app` may challenge non-browser clients; this script sends browser-like headers.
- `api.animechan.io` can rate-limit aggressively on free access.
- `quote_cache.json` is created automatically after successful API calls.
