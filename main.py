"""Receipt extractor — entry point."""

from dotenv import load_dotenv

load_dotenv()

from auth import get_gmail_service
from email_fetcher import fetch_receipt_emails, get_email_body, get_email_headers
from receipt_parser import parse_receipt
from exporter import export_to_csv


def main():
    print("Authenticating with Gmail...")
    service = get_gmail_service()

    print("Fetching receipt emails...")
    emails = fetch_receipt_emails(service)
    print(f"Found {len(emails)} emails.")

    receipts = []
    for email in emails:
        headers = get_email_headers(email)
        body = get_email_body(email)
        receipt = parse_receipt(
            subject=headers["subject"],
            sender=headers["from"],
            date=headers["date"],
            body=body,
        )
        receipts.append(receipt)

    export_to_csv(receipts)


if __name__ == "__main__":
    main()
