import re
import base64
from gmail_auth import authenticate_gmail

SHIPPING_QUERY = 'in:inbox ("tracking number" OR "track package" OR subject:"shipped" OR subject:"parcel" OR subject:"delivery" OR subject:"on its way") -category:promotions -"free delivery" -"off"'

TRACKING_PATTERN = r'\b[A-Z]{2}[0-9]{9}GB\b|\b[0-9]{10,22}\b'


def extract_tracking_number(text):
    if not text:
        return None
    match = re.search(TRACKING_PATTERN, text)
    return match.group(0) if match else None


def _decode_body(payload):
    """Recursively extract and decode the email body, preferring text/plain over text/html."""
    mime_type = payload.get('mimeType', '')

    if mime_type in ('text/plain', 'text/html'):
        data = payload.get('body', {}).get('data')
        if data:
            decoded = base64.urlsafe_b64decode(data).decode('utf-8', errors='replace')
            # Strip HTML tags when falling back to text/html so regex works cleanly
            if mime_type == 'text/html':
                decoded = re.sub(r'<[^>]+>', ' ', decoded)
            return decoded

    # Recurse into parts — try text/plain first across all parts, then text/html
    parts = payload.get('parts', [])
    plain = next(
        (_decode_body(p) for p in parts if p.get('mimeType') == 'text/plain'),
        None
    )
    if plain:
        return plain

    for part in parts:
        result = _decode_body(part)
        if result:
            return result

    return None


def fetch_shipping_emails(service, max_results=5):
    results = service.users().messages().list(
        userId='me',
        q=SHIPPING_QUERY,
        maxResults=max_results
    ).execute()

    messages = results.get('messages', [])
    if not messages:
        print("No shipping-related emails found.")
        return []

    emails = []
    for msg in messages:
        full_msg = service.users().messages().get(
            userId='me',
            id=msg['id'],
            format='full',
        ).execute()

        payload = full_msg.get('payload', {})
        headers = payload.get('headers', [])
        subject = next(
            (h['value'] for h in headers if h['name'] == 'Subject'),
            '(No Subject)'
        )
        snippet = full_msg.get('snippet', '')
        body = _decode_body(payload)

        tracking_number = extract_tracking_number(body) or extract_tracking_number(snippet)

        emails.append({
            'id': msg['id'],
            'subject': subject,
            'snippet': snippet,
            'tracking_number': tracking_number,
        })

    return emails


if __name__ == '__main__':
    service = authenticate_gmail()
    emails = fetch_shipping_emails(service)

    if emails:
        print(f"Found {len(emails)} shipping-related email(s):\n")
        for i, email in enumerate(emails, start=1):
            print(f"--- Email {i} ---")
            print(f"Subject         : {email['subject']}")
            print(f"Snippet         : {email['snippet']}")
            print(f"Tracking Number : {email['tracking_number'] or 'Not found'}")
            print()
