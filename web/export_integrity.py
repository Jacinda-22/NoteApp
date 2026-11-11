import os
import hmac
import hashlib


def get_hmac_key():
    key = os.environ.get("NOTES_HMAC_KEY")
    if not key:
        raise RuntimeError("NOTES_HMAC_KEY is not configured")
    return key.encode("utf-8")


def sign_export(csv_text):
    key = get_hmac_key()
    data = csv_text.encode("utf-8")

    signature = hmac.new(
        key,
        data,
        hashlib.sha256
    ).hexdigest()

    return csv_text + "# HMAC-SHA256: " + signature + "\n"


def verify_export(signed_text):
    marker = "# HMAC-SHA256: "

    if marker not in signed_text:
        return False

    csv_text, signature = signed_text.rsplit(marker, 1)
    signature = signature.strip()

    expected = hmac.new(
        get_hmac_key(),
        csv_text.encode("utf-8"),
        hashlib.sha256
    ).hexdigest()

    return hmac.compare_digest(signature, expected)
