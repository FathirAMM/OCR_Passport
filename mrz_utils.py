"""Helpers for passport MRZ data (the two lines of <<< text at the bottom of a passport).

Pure Python, no OCR here, so it is easy to test. Follows ICAO Document 9303.
"""

from __future__ import annotations

from datetime import date
from typing import Dict, Optional

_WEIGHTS = (7, 3, 1)


def char_value(c: str) -> int:
    if c.isdigit():
        return int(c)
    if "A" <= c <= "Z":
        return ord(c) - ord("A") + 10
    return 0  # '<' filler and anything unexpected


def check_digit(field: str) -> str:
    """ICAO 9303 check digit: weights 7, 3, 1 repeating, sum modulo 10."""
    total = sum(char_value(c) * _WEIGHTS[i % 3] for i, c in enumerate(field.upper()))
    return str(total % 10)


def is_valid(field: str, digit: str) -> bool:
    return bool(digit) and check_digit(field) == digit


def clean_name(value: str) -> str:
    """'JOHN<<PAUL<<<<' -> 'JOHN PAUL'. OCR often adds stray 'K' or 'X' fillers at the end."""
    parts = [p for p in (value or "").replace("<", " ").split() if p]
    while parts and set(parts[-1]) <= {"K", "X"} and len(parts[-1]) > 2:
        parts.pop()
    return " ".join(parts).title()


def parse_mrz_date(yymmdd: str, kind: str = "birth", today: Optional[date] = None) -> Optional[date]:
    """Turn YYMMDD into a date. Birth dates are in the past; expiry dates can be in the future."""
    today = today or date.today()
    if not yymmdd or len(yymmdd) != 6 or not yymmdd.isdigit():
        return None
    yy, mm, dd = int(yymmdd[:2]), int(yymmdd[2:4]), int(yymmdd[4:])
    century = 2000 if kind == "expiry" else (2000 if 2000 + yy <= today.year else 1900)
    if kind == "expiry" and 2000 + yy > today.year + 20:
        century = 1900
    try:
        return date(century + yy, mm, dd)
    except ValueError:
        return None


def age_on(birth: date, today: Optional[date] = None) -> int:
    today = today or date.today()
    return today.year - birth.year - ((today.month, today.day) < (birth.month, birth.day))


def summarize(mrz: Dict[str, str], today: Optional[date] = None) -> Dict[str, object]:
    """Build a readable result from passporteye's MRZ dict, with check-digit results."""
    today = today or date.today()
    birth = parse_mrz_date(mrz.get("date_of_birth", ""), "birth", today)
    expiry = parse_mrz_date(mrz.get("expiration_date", ""), "expiry", today)
    checks = {
        "Passport number": is_valid(mrz.get("number", ""), mrz.get("check_number", "")),
        "Date of birth": is_valid(mrz.get("date_of_birth", ""), mrz.get("check_date_of_birth", "")),
        "Expiry date": is_valid(mrz.get("expiration_date", ""), mrz.get("check_expiration_date", "")),
    }
    personal = (mrz.get("personal_number") or "").replace("<", "")
    return {
        "Given names": clean_name(mrz.get("names", "")),
        "Surname": clean_name(mrz.get("surname", "")),
        "Nationality": (mrz.get("nationality") or "").replace("<", ""),
        "Issuing country": (mrz.get("country") or "").replace("<", ""),
        "Passport number": (mrz.get("number") or "").replace("<", ""),
        "Personal number (NIC)": personal or "-",
        "Sex": {"M": "Male", "F": "Female"}.get(mrz.get("sex", ""), "Unspecified"),
        "Date of birth": birth.isoformat() if birth else "Unreadable",
        "Age": age_on(birth, today) if birth else "-",
        "Expiry date": expiry.isoformat() if expiry else "Unreadable",
        "Status": ("Expired" if expiry < today else "Valid") if expiry else "Unknown",
        "Document type": (mrz.get("type") or "").replace("<", "") or "-",
        "checks": checks,
        "all_checks_pass": all(checks.values()),
    }
