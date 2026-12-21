"""Sandbox card gateway.

Nothing here talks to a real processor and no card number is stored: the
gateway keeps the brand, the last four digits and a reference. The rules below
exist so the checkout path has real branches to test against.
"""

import hashlib
import re
import secrets
from datetime import date

CARD_RE = re.compile(r"^\d{13,19}$")


def digits(value: str) -> str:
    return re.sub(r"\D", "", value or "")


def luhn(number: str) -> bool:
    total = 0
    for index, char in enumerate(reversed(number)):
        digit = int(char)
        if index % 2 == 1:
            digit *= 2
            if digit > 9:
                digit -= 9
        total += digit
    return total % 10 == 0


def brand(number: str) -> str:
    if number.startswith("4"):
        return "Visa"
    if number[:2] in {"51", "52", "53", "54", "55"}:
        return "Mastercard"
    if number[:2] in {"34", "37"}:
        return "Amex"
    return "Card"


def validate(number: str, exp_month: str, exp_year: str, cvc: str) -> dict:
    """Return {ok, error, brand, last4, reference} without charging anything."""
    num = digits(number)
    if not CARD_RE.match(num) or not luhn(num):
        return {"ok": False, "error": "That card number is not valid."}
    try:
        month = int(exp_month)
        year = int(exp_year)
    except (TypeError, ValueError):
        return {"ok": False, "error": "Enter the expiry as MM / YY."}
    if year < 100:
        year += 2000
    if not 1 <= month <= 12:
        return {"ok": False, "error": "Enter the expiry as MM / YY."}
    today = date.today()
    if (year, month) < (today.year, today.month):
        return {"ok": False, "error": "That card has expired."}
    if not re.match(r"^\d{3,4}$", digits(cvc)):
        return {"ok": False, "error": "Enter the 3 or 4 digit security code."}
    if num.startswith("4000"):
        return {"ok": False, "error": "The card was declined by the issuer."}
    reference = "sbx_" + hashlib.sha256(f"{num}:{secrets.token_hex(8)}".encode()).hexdigest()[:18]
    return {
        "ok": True,
        "error": None,
        "brand": brand(num),
        "last4": num[-4:],
        "reference": reference,
    }
