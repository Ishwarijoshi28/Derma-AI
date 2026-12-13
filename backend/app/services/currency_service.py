import re
import time
import threading
import logging
from typing import Any, Dict, Optional, Tuple
import requests

logger = logging.getLogger(__name__)

_RATE_CACHE_TTL_SECONDS = 6 * 3600  # 6 hours
_RATE_LOCK = threading.Lock()
_RATE_CACHE: Dict[str, Any] = {
    "rate": None,
    "source": None,
    "date": None,
    "fetched_at": 0.0,
}

_NUMBER_PATTERN = re.compile(r"\d+(?:,\d+)*(?:\.\d+)?")


def clear_rate_cache() -> None:
    """Clears the in-memory exchange-rate cache (primarily for deterministic testing)."""
    with _RATE_LOCK:
        _RATE_CACHE["rate"] = None
        _RATE_CACHE["source"] = None
        _RATE_CACHE["date"] = None
        _RATE_CACHE["fetched_at"] = 0.0


def _fetch_rate_from_providers() -> Tuple[Optional[float], Optional[str], Optional[str]]:
    """Fetches the latest USD -> INR exchange rate from live public exchange-rate providers.

    Never falls back to a hardcoded rate; returns (None, None, None) if all providers fail.
    """
    providers = [
        (
            "frankfurter.app",
            "https://api.frankfurter.app/latest?from=USD&to=INR",
            lambda data: (
                float(data["rates"]["INR"]) if data.get("rates", {}).get("INR") else None,
                str(data.get("date") or ""),
            ),
        ),
        (
            "open.er-api.com",
            "https://open.er-api.com/v6/latest/USD",
            lambda data: (
                float(data["rates"]["INR"]) if data.get("rates", {}).get("INR") else None,
                str(data.get("time_last_update_utc") or ""),
            ),
        ),
    ]

    for source_name, url, extractor in providers:
        try:
            resp = requests.get(url, timeout=5)
            if resp.status_code != 200:
                continue
            payload = resp.json()
            rate, as_of = extractor(payload)
            if rate and rate > 0:
                return float(rate), source_name, as_of or None
        except Exception as exc:
            logger.warning("Exchange-rate provider %s unavailable: %s", source_name, exc)
            continue

    return None, None, None


def get_usd_to_inr_rate(force_refresh: bool = False) -> Tuple[Optional[float], Optional[str], Optional[str]]:
    """Returns cached or freshly fetched (usd_to_inr_rate, source, as_of_date)."""
    now = time.time()
    with _RATE_LOCK:
        cached_rate = _RATE_CACHE.get("rate")
        if (
            not force_refresh
            and cached_rate is not None
            and (now - float(_RATE_CACHE.get("fetched_at", 0.0))) < _RATE_CACHE_TTL_SECONDS
        ):
            return cached_rate, _RATE_CACHE.get("source"), _RATE_CACHE.get("date")

    rate, source, as_of = _fetch_rate_from_providers()
    if rate is not None:
        with _RATE_LOCK:
            _RATE_CACHE["rate"] = rate
            _RATE_CACHE["source"] = source
            _RATE_CACHE["date"] = as_of
            _RATE_CACHE["fetched_at"] = time.time()
        return rate, source, as_of

    return None, None, None


def _format_indian_integer(value: int) -> str:
    """Formats a non-negative integer using Indian numbering commas (e.g. 1,499 or 1,25,000)."""
    sign = "-" if value < 0 else ""
    digits = str(abs(value))
    if len(digits) <= 3:
        return f"{sign}{digits}"
    last_three = digits[-3:]
    rest = digits[:-3]
    groups = []
    while len(rest) > 2:
        groups.append(rest[-2:])
        rest = rest[:-2]
    if rest:
        groups.append(rest)
    groups.reverse()
    return f"{sign}{','.join(groups)},{last_three}"


def format_inr(amount: float) -> str:
    return f"₹{_format_indian_integer(int(round(amount)))}"


def format_usd(amount: float) -> str:
    return f"${amount:,.2f}"


def _extract_numbers(price_text: str) -> list[float]:
    nums = []
    for match in _NUMBER_PATTERN.findall(price_text):
        try:
            val = float(match.replace(",", ""))
            if val >= 0:
                nums.append(val)
        except ValueError:
            continue
    return nums


def _detect_source_price(product: Dict[str, Any]) -> Tuple[Optional[str], str]:
    """Determines the preserved original currency ('USD' or 'INR') and price string."""
    raw_price = str(product.get("price") or "").strip()
    if raw_price:
        upper = raw_price.upper()
        if "₹" in raw_price or re.search(r"\bINR\b", upper) or "RS." in upper:
            return "INR", raw_price
        if "$" in raw_price or re.search(r"\bUSD\b", upper):
            return "USD", raw_price
        return None, raw_price

    raw_inr = str(product.get("price_inr") or "").strip()
    raw_usd = str(product.get("price_usd") or "").strip()
    if raw_inr and not raw_usd:
        return "INR", raw_inr
    if raw_usd and not raw_inr:
        return "USD", raw_usd
    if raw_usd:
        return "USD", raw_usd
    if raw_inr:
        return "INR", raw_inr
    return None, ""


def convert_price_dual_currency(product: Dict[str, Any]) -> Dict[str, Any]:
    """Preserves original product price & currency and converts to the other currency via live rate."""
    if not isinstance(product, dict):
        return product

    out = dict(product)
    source_currency, original_price = _detect_source_price(out)

    # Always preserve original raw price text untouched
    if "price" not in out or out.get("price") is None:
        out["price"] = original_price

    if source_currency not in ("USD", "INR") or not original_price:
        out["price_usd"] = None
        out["price_inr"] = None
        out["source_currency"] = None
        out["exchange_rate_usd_to_inr"] = None
        out["exchange_rate_date"] = None
        out["exchange_rate_source"] = None
        out["currency_status"] = "unavailable"
        return out

    nums = _extract_numbers(original_price)
    if not nums:
        out["price_usd"] = original_price if source_currency == "USD" else None
        out["price_inr"] = original_price if source_currency == "INR" else None
        out["source_currency"] = source_currency
        out["exchange_rate_usd_to_inr"] = None
        out["exchange_rate_date"] = None
        out["exchange_rate_source"] = None
        out["currency_status"] = "unavailable"
        return out

    rate, source_name, as_of = get_usd_to_inr_rate()
    out["source_currency"] = source_currency
    out["exchange_rate_usd_to_inr"] = round(rate, 4) if rate else None
    out["exchange_rate_date"] = as_of
    out["exchange_rate_source"] = source_name

    if source_currency == "USD":
        out["price_usd"] = original_price
        if rate is None:
            out["price_inr"] = None
            out["currency_status"] = "rate_unavailable"
        else:
            if len(nums) >= 2:
                out["price_inr"] = f"{format_inr(nums[0] * rate)} - {format_inr(nums[1] * rate)}"
            else:
                out["price_inr"] = format_inr(nums[0] * rate)
            out["currency_status"] = "converted"
    else:  # source_currency == "INR"
        out["price_inr"] = original_price
        if rate is None:
            out["price_usd"] = None
            out["currency_status"] = "rate_unavailable"
        else:
            if len(nums) >= 2:
                out["price_usd"] = f"{format_usd(nums[0] / rate)} - {format_usd(nums[1] / rate)}"
            else:
                out["price_usd"] = format_usd(nums[0] / rate)
            out["currency_status"] = "converted"

    return out
