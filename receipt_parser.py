"""Parse receipt data from email bodies."""

import re
from dataclasses import dataclass, field


@dataclass
class Receipt:
    subject: str = ""
    sender: str = ""
    date: str = ""
    amount: str = ""
    currency: str = ""
    vendor: str = ""
    raw_body: str = ""
    extra: dict = field(default_factory=dict)


# Simple regex patterns — expand as needed
AMOUNT_RE = re.compile(r"(?:total|amount|charged|paid)[^\d]*?([\$£€]?\s*\d{1,6}(?:[.,]\d{2}))", re.IGNORECASE)
CURRENCY_RE = re.compile(r"(USD|AUD|EUR|GBP|\$|£|€)", re.IGNORECASE)


def parse_receipt(subject: str, sender: str, date: str, body: str) -> Receipt:
    """Extract receipt fields from an email."""
    receipt = Receipt(subject=subject, sender=sender, date=date, raw_body=body)

    amount_match = AMOUNT_RE.search(body)
    if amount_match:
        receipt.amount = amount_match.group(1).strip()

    currency_match = CURRENCY_RE.search(body)
    if currency_match:
        receipt.currency = currency_match.group(1).upper()

    # Derive vendor from sender email domain
    email_match = re.search(r"@([\w.-]+)", sender)
    if email_match:
        domain = email_match.group(1)
        receipt.vendor = domain.split(".")[0].capitalize()

    return receipt
