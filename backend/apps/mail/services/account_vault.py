"""Encryption of connected-account credentials (passwords and OAuth tokens) at rest.

Values are stored as ``client-account:<Fernet token>``, with a key derived from Django's
``SECRET_KEY`` for this purpose only. Nothing decrypts them for display: the API never
returns a stored password or token.
"""

from __future__ import annotations

import base64
import hashlib

from cryptography.fernet import Fernet, InvalidToken
from django.conf import settings

PREFIX = 'client-account:'


class VaultError(Exception):
    """The stored value cannot be decrypted (for example, SECRET_KEY changed)."""


def _fernet() -> Fernet:
    seed = f'webmail-client-account:{settings.SECRET_KEY}'.encode()
    return Fernet(base64.urlsafe_b64encode(hashlib.sha256(seed).digest()))


def is_encrypted(value: object) -> bool:
    return isinstance(value, str) and value.startswith(PREFIX)


def encrypt(plain: str) -> str:
    if not plain:
        return ''
    return PREFIX + _fernet().encrypt(plain.encode('utf-8')).decode('ascii')


def decrypt(stored: str) -> str:
    if not stored:
        return ''
    if not is_encrypted(stored):
        raise VaultError('the stored credential is not encrypted')
    try:
        return _fernet().decrypt(stored[len(PREFIX) :].encode('ascii')).decode('utf-8')
    except (InvalidToken, ValueError) as exc:
        raise VaultError(
            'the stored credential cannot be decrypted; reconnect the account'
        ) from exc
