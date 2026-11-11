import os
import base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def get_aes_key():
    key_b64 = os.environ.get("NOTES_ENC_KEY")
    if not key_b64:
        raise RuntimeError("NOTES_ENC_KEY is not configured")

    key = base64.urlsafe_b64decode(key_b64)
    if len(key) != 32:
        raise ValueError("AES key must be 32 bytes")
    return key


def encrypt_comment(comment, note_id):
    if comment is None:
        return None

    aes = AESGCM(get_aes_key())
    nonce = os.urandom(12)
    aad = str(note_id).encode("utf-8")

    ciphertext = aes.encrypt(
        nonce,
        comment.encode("utf-8"),
        aad
    )

    encoded = base64.urlsafe_b64encode(
        nonce + ciphertext
    ).decode("ascii")

    return "enc:v1:" + encoded


def decrypt_comment(comment, note_id):
    if comment is None:
        return None

    if not comment.startswith("enc:v1:"):
        return comment

    aes = AESGCM(get_aes_key())
    data = base64.urlsafe_b64decode(comment[7:])

    nonce = data[:12]
    ciphertext = data[12:]
    aad = str(note_id).encode("utf-8")

    plaintext = aes.decrypt(
        nonce,
        ciphertext,
        aad
    )

    return plaintext.decode("utf-8")


def decrypt_rows(rows):
    for row in rows:
        if row.get("comment") is not None:
            row["comment"] = decrypt_comment(
                row["comment"],
                row["id"]
            )
    return rows
