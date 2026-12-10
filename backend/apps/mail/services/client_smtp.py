"""SMTP submission for a connected mail account (standard library only: smtplib + email).

Sends through port 465 (SSL) or 587 (STARTTLS), with a password or OAuth (XOAUTH2).
TLS is verified unless the account was explicitly saved with the insecure option on.
"""

from __future__ import annotations

import base64
import binascii
import smtplib
import socket
from contextlib import suppress
from email.message import EmailMessage
from email.utils import formatdate, make_msgid
from typing import Any

from django.core.exceptions import ValidationError
from django.core.validators import validate_email

from backend.apps.mail.services import client_providers
from backend.apps.mail.services.account_vault import VaultError, decrypt
from backend.apps.mail.services.client_errors import ClientMailError
from backend.apps.mail.services.client_imap import access_token, ssl_context, validate_host

CONNECT_TIMEOUT = 20
MAX_ATTACHMENT_BYTES = 25 * 1024 * 1024
MAX_ATTACHMENTS = 20
MAX_TOTAL_BYTES = 40 * 1024 * 1024


def _password(account: Any) -> str:
    try:
        value = decrypt(account.encrypted_password)
    except VaultError as exc:
        raise ClientMailError('vault_error', str(exc)) from exc
    if not value:
        raise ClientMailError('auth_failed', 'This account has no saved password.')
    return value


def _addresses(values: object) -> list[str]:
    if isinstance(values, str):
        items = values.replace(';', ',').split(',')
    elif isinstance(values, list | tuple):
        items = [str(item) for item in values]
    else:
        items = []
    addresses: list[str] = []
    for item in items:
        address = item.strip().replace('\r', '').replace('\n', '')
        if not address:
            continue
        try:
            validate_email(address)
        except ValidationError as exc:
            raise ClientMailError(
                'validation', f'That recipient address is not valid: {address}'
            ) from exc
        addresses.append(address)
    return addresses


def _header(value: object, name: str, *, required: bool = False) -> str:
    text = str(value or '').replace('\r', ' ').replace('\n', ' ').strip()
    if required and not text:
        raise ClientMailError('validation', f'{name} is required.')
    return text


def _attachments(values: object) -> list[tuple[str, str, bytes]]:
    if not isinstance(values, list):
        return []
    if len(values) > MAX_ATTACHMENTS:
        raise ClientMailError('validation', 'Too many attachments (the limit is 20).')
    prepared: list[tuple[str, str, bytes]] = []
    total = 0
    for item in values:
        if not isinstance(item, dict):
            raise ClientMailError('validation', 'An attachment is not valid.')
        encoded = str(item.get('content') or '')
        if encoded.startswith('data:') and ',' in encoded:
            encoded = encoded.split(',', 1)[1]
        try:
            content = base64.b64decode(encoded, validate=True)
        except (ValueError, binascii.Error) as exc:
            raise ClientMailError('validation', 'An attachment is not valid.') from exc
        if len(content) > MAX_ATTACHMENT_BYTES:
            raise ClientMailError('validation', 'An attachment is larger than 25 MB.')
        total += len(content)
        if total > MAX_TOTAL_BYTES:
            raise ClientMailError('validation', 'The attachments are larger than 40 MB in total.')
        filename = _header(item.get('filename') or 'attachment', 'Attachment name')
        content_type = _header(
            item.get('content_type') or 'application/octet-stream', 'Attachment type'
        )
        prepared.append((filename, content_type, content))
    return prepared


def _open(account: Any) -> smtplib.SMTP:
    host = validate_host(account.smtp_host)
    port = int(account.smtp_port or 587)
    insecure = bool(account.smtp_insecure)
    try:
        if account.smtp_security == 'ssl':
            return smtplib.SMTP_SSL(
                host, port, context=ssl_context(insecure), timeout=CONNECT_TIMEOUT
            )
        server = smtplib.SMTP(host, port, timeout=CONNECT_TIMEOUT)
        server.ehlo()
        server.starttls(context=ssl_context(insecure))
        server.ehlo()
        return server
    except ClientMailError:
        raise
    except (socket.gaierror, TimeoutError, OSError) as exc:
        raise ClientMailError('connection_failed', f'Cannot reach {host}:{port} ({exc})') from exc
    except Exception as exc:
        raise ClientMailError('connection_failed', f'SMTP connection failed: {exc}') from exc


def _login(server: smtplib.SMTP, account: Any) -> None:
    try:
        token = access_token(account) if client_providers.is_oauth(account.provider) else ''
    except ClientMailError:
        raise
    try:
        if token:
            payload = client_providers.build_xoauth2_string(
                account.username or account.email, token
            )
            server.auth('XOAUTH2', lambda _challenge=None: payload)
        else:
            server.login(account.username or account.email, _password(account))
    except smtplib.SMTPAuthenticationError as exc:
        raise ClientMailError(
            'auth_failed', 'The mail server rejected the email or password.'
        ) from exc
    except smtplib.SMTPException as exc:
        raise ClientMailError('auth_failed', f'SMTP sign-in failed: {exc}') from exc


def send_message(
    account: Any,
    *,
    to: object,
    subject: object,
    body_text: object = '',
    body_html: object = '',
    cc: object = None,
    bcc: object = None,
    attachments: object = None,
    in_reply_to: object = '',
) -> str:
    recipients = _addresses(to)
    if not recipients:
        raise ClientMailError('validation', 'At least one recipient is required.')
    clean_subject = _header(subject, 'Subject', required=True)
    carbon = _addresses(cc)
    blind = _addresses(bcc)
    message = EmailMessage()
    message['From'] = account.email
    message['To'] = ', '.join(recipients)
    if carbon:
        message['Cc'] = ', '.join(carbon)
    message['Subject'] = clean_subject
    message['Date'] = formatdate(localtime=True)
    message['Message-ID'] = make_msgid(domain=account.email.split('@')[-1] or None)
    reply_to = _header(in_reply_to, 'In-Reply-To')
    if reply_to:
        message['In-Reply-To'] = reply_to
        message['References'] = reply_to
    html = str(body_html or '')
    text = str(body_text or '')
    message.set_content(text)
    if html:
        message.add_alternative(html, subtype='html')
    for filename, content_type, content in _attachments(attachments):
        maintype, _, subtype = content_type.partition('/')
        message.add_attachment(
            content,
            maintype=maintype or 'application',
            subtype=subtype or 'octet-stream',
            filename=filename,
        )
    server = _open(account)
    try:
        _login(server, account)
        try:
            server.send_message(
                message, from_addr=account.email, to_addrs=[*recipients, *carbon, *blind]
            )
        except smtplib.SMTPException as exc:
            raise ClientMailError(
                'send_failed', f'The mail server rejected the message: {exc}'
            ) from exc
    finally:
        with suppress(Exception):
            server.quit()
    return str(message['Message-ID'])


def test_smtp(account: Any) -> dict[str, bool]:
    server = _open(account)
    try:
        _login(server, account)
    finally:
        with suppress(Exception):
            server.quit()
    return {'smtp': True}
