"""Fetch emails from Gmail matching receipt-related queries."""

import base64
import os


DEFAULT_QUERY = os.getenv(
    "EMAIL_QUERY",
    "subject:receipt OR subject:invoice OR subject:order confirmation",
)
MAX_RESULTS = int(os.getenv("MAX_RESULTS", 500))


def fetch_receipt_emails(service, query: str = DEFAULT_QUERY, max_results: int = MAX_RESULTS) -> list[dict]:
    """Return a list of raw email dicts matching the query."""
    messages = []
    page_token = None

    while True:
        kwargs = {"userId": "me", "q": query, "maxResults": min(max_results - len(messages), 100)}
        if page_token:
            kwargs["pageToken"] = page_token

        result = service.users().messages().list(**kwargs).execute()
        batch = result.get("messages", [])
        messages.extend(batch)

        page_token = result.get("nextPageToken")
        if not page_token or len(messages) >= max_results:
            break

    emails = []
    for msg in messages:
        full = service.users().messages().get(userId="me", id=msg["id"], format="full").execute()
        emails.append(full)

    return emails


def get_email_body(message: dict) -> str:
    """Extract plain-text or HTML body from a Gmail message."""
    payload = message.get("payload", {})
    parts = payload.get("parts", [])

    def decode(data: str) -> str:
        return base64.urlsafe_b64decode(data + "==").decode("utf-8", errors="ignore")

    if not parts:
        body_data = payload.get("body", {}).get("data", "")
        return decode(body_data) if body_data else ""

    for part in parts:
        if part.get("mimeType") == "text/plain":
            return decode(part["body"].get("data", ""))

    for part in parts:
        if part.get("mimeType") == "text/html":
            return decode(part["body"].get("data", ""))

    return ""


def get_email_headers(message: dict) -> dict:
    """Extract useful headers (subject, from, date) from a Gmail message."""
    headers = {h["name"].lower(): h["value"] for h in message.get("payload", {}).get("headers", [])}
    return {
        "subject": headers.get("subject", ""),
        "from": headers.get("from", ""),
        "date": headers.get("date", ""),
    }
