import json
import random
import sys
from dataclasses import dataclass
from pathlib import Path
from time import sleep
import requests
YURIPPE_URL = "https://yurippe.vercel.app/api/quotes?random=1"
ANIMECHAN_URL = "https://api.animechan.io/v1/quotes/random"
YURIPPE_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/123.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json,text/plain,*/*",
    "Referer": "https://yurippe.vercel.app/",
}

CACHE_PATH = Path(__file__).with_name("quote_cache.json")
CACHE_MAX_ITEMS = 200
RETRY_COUNT = 2

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


@dataclass
class AnimeQuote:
    text: str
    character: str
    anime: str
    source: str = "live"


def _read_animechan_quote(payload: dict) -> AnimeQuote:
    if payload.get("status") != "success":
        raise ValueError("Animechan returned a non-success payload.")

    data = payload.get("data", {})
    text = data.get("content") or data.get("quote")

    character_obj = data.get("character", {})
    character = character_obj.get("name") if isinstance(character_obj, dict) else str(character_obj)

    anime_obj = data.get("anime", {})
    anime = anime_obj.get("name") if isinstance(anime_obj, dict) else str(anime_obj)

    if not text or not character or not anime:
        raise ValueError("Animechan payload is missing required fields.")

    return AnimeQuote(text=text.strip(), character=character.strip(), anime=anime.strip(), source="animechan")


def _read_yurippe_quote(payload: object) -> AnimeQuote:
    if isinstance(payload, list):
        if not payload:
            raise ValueError("Yurippe returned an empty list.")
        item = payload[0]
    elif isinstance(payload, dict):
        quotes = payload.get("quotes")
        if isinstance(quotes, list) and quotes:
            item = quotes[0]
        else:
            item = payload
    else:
        raise ValueError("Unexpected Yurippe payload type.")

    if not isinstance(item, dict):
        raise ValueError("Yurippe quote item is not an object.")

    text = str(item.get("quote", "")).strip()
    character = str(item.get("character", "")).strip()
    anime = str(item.get("show", "")).strip()

    if not text or not character or not anime:
        raise ValueError("Yurippe payload is missing required fields.")

    return AnimeQuote(text=text, character=character, anime=anime, source="yurippe")


def _quote_to_dict(quote: AnimeQuote) -> dict:
    return {
        "text": quote.text,
        "character": quote.character,
        "anime": quote.anime,
    }


def _quote_from_dict(item: dict, source: str = "cache") -> AnimeQuote | None:
    text = str(item.get("text", "")).strip()
    character = str(item.get("character", "")).strip()
    anime = str(item.get("anime", "")).strip()
    if not text or not character or not anime:
        return None
    return AnimeQuote(text=text, character=character, anime=anime, source=source)


def _load_cache() -> list[AnimeQuote]:
    if not CACHE_PATH.exists():
        return []

    try:
        with CACHE_PATH.open("r", encoding="utf-8-sig") as f:
            payload = json.load(f)
    except (OSError, ValueError, TypeError):
        return []

    if not isinstance(payload, list):
        return []

    result: list[AnimeQuote] = []
    for item in payload:
        if isinstance(item, dict):
            quote = _quote_from_dict(item)
            if quote:
                result.append(quote)
    return result


def _save_quote_to_cache(quote: AnimeQuote) -> None:
    existing = _load_cache()
    key = (quote.text.lower(), quote.character.lower(), quote.anime.lower())
    deduped: list[AnimeQuote] = []
    seen = {key}

    deduped.append(AnimeQuote(text=quote.text, character=quote.character, anime=quote.anime, source="cache"))
    for item in existing:
        item_key = (item.text.lower(), item.character.lower(), item.anime.lower())
        if item_key not in seen:
            deduped.append(item)
            seen.add(item_key)
        if len(deduped) >= CACHE_MAX_ITEMS:
            break

    try:
        with CACHE_PATH.open("w", encoding="utf-8") as f:
            json.dump([_quote_to_dict(item) for item in deduped], f, ensure_ascii=False, indent=2)
    except OSError:
        return


def _pick_cached_quote() -> AnimeQuote | None:
    cached = _load_cache()
    if not cached:
        return None
    return random.choice(cached)


def _request_with_retry(
    url: str,
    timeout_seconds: int,
    provider_name: str,
    headers: dict[str, str] | None = None,
) -> requests.Response:
    last_error = f"{provider_name} request failed."
    for attempt in range(RETRY_COUNT + 1):
        try:
            response = requests.get(url, headers=headers, timeout=timeout_seconds)
        except requests.exceptions.Timeout:
            last_error = f"{provider_name} request timed out."
        except requests.exceptions.ConnectionError:
            last_error = f"Unable to reach {provider_name}. Check your internet connection."
        else:
            if response.status_code == 200:
                return response

            if response.status_code in (403, 429):
                last_error = f"{provider_name} is rate-limited or blocked (HTTP {response.status_code})."
            elif response.status_code >= 500:
                last_error = f"{provider_name} server error (HTTP {response.status_code})."
            else:
                last_error = f"{provider_name} request failed with HTTP {response.status_code}."

        if attempt < RETRY_COUNT:
            sleep(1.5 * (2**attempt))

    raise RuntimeError(last_error)


def _fetch_from_yurippe(timeout_seconds: int) -> AnimeQuote:
    response = _request_with_retry(
        url=YURIPPE_URL,
        timeout_seconds=timeout_seconds,
        provider_name="Yurippe",
        headers=YURIPPE_HEADERS,
    )
    try:
        payload = response.json()
    except ValueError as exc:
        raise RuntimeError("Yurippe returned non-JSON response.") from exc
    try:
        return _read_yurippe_quote(payload)
    except ValueError as exc:
        raise RuntimeError(f"Unexpected Yurippe response format: {exc}") from exc


def _fetch_from_animechan(timeout_seconds: int) -> AnimeQuote:
    response = _request_with_retry(
        url=ANIMECHAN_URL,
        timeout_seconds=timeout_seconds,
        provider_name="Animechan",
    )
    try:
        payload = response.json()
    except ValueError as exc:
        raise RuntimeError("Animechan returned non-JSON response.") from exc
    try:
        return _read_animechan_quote(payload)
    except ValueError as exc:
        raise RuntimeError(f"Unexpected Animechan response format: {exc}") from exc


def fetch_random_quote(timeout_seconds: int = 10) -> AnimeQuote:
    failures: list[str] = []
    for fetcher in (_fetch_from_yurippe, _fetch_from_animechan):
        try:
            quote = fetcher(timeout_seconds=timeout_seconds)
        except RuntimeError as err:
            failures.append(str(err))
        else:
            _save_quote_to_cache(quote)
            return quote

    cached_quote = _pick_cached_quote()
    if cached_quote:
        return cached_quote

    if failures:
        raise RuntimeError("All providers failed: " + " | ".join(failures))
    raise RuntimeError("No quote provider available.")


def main() -> int:
    try:
        quote = fetch_random_quote()
    except RuntimeError as err:
        print(f"Error: {err}", file=sys.stderr)
        return 1

    suffix = " [cached]" if quote.source == "cache" else f" [{quote.source}]"
    print(f"\"{quote.text}\" - {quote.character} ({quote.anime}){suffix}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
