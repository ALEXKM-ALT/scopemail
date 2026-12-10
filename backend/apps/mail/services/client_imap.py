"""IMAP access for a connected mail account (standard library only: imaplib + email).

Reads folders, headers and MIME bodies, and changes flags or folders. TLS is verified
unless the account was explicitly saved with the insecure option on. Hosts are checked
before connecting so a saved account cannot be used to reach loopback or cloud metadata.
"""

from __future__ import annotations

import email
import email.header
import email.utils
import imaplib
import ipaddress
import re
import socket
import ssl
from contextlib import suppress
from datetime import UTC, datetime
from typing import Any

from django.conf import settings
from django.utils import timezone

from backend.apps.mail.services import client_providers
from backend.apps.mail.services.account_vault import VaultError, decrypt, encrypt
from backend.apps.mail.services.client_errors import ClientMailError

CONNECT_TIMEOUT = 15
MAX_LIMIT = 200
MAX_FOLDER = 255
BLOCKED_HOSTS = {'localhost', 'metadata', 'metadata.google.internal', 'instance-data'}


def ssl_context(insecure: bool = False) -> ssl.SSLContext:
    context = ssl.create_default_context()
    if insecure:
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE
    return context


def _quote(value: str) -> str:
    safe = str(value or '').replace('\r', '').replace('\n', '')[:MAX_FOLDER]
    if not safe:
        raise ClientMailError('validation', 'A folder name is required.')
    return '"' + safe.replace('\\', '\\\\').replace('"', '\\"') + '"'


def validate_host(host: str) -> str:
    value = str(host or '').strip()
    if not value or len(value) > 255 or any(ch.isspace() for ch in value):
        raise ClientMailError('validation', 'Enter a valid mail server host name.')
    if value.lower() in BLOCKED_HOSTS:
        raise ClientMailError('host_blocked', 'That mail server address is not allowed.')
    try:
        infos = socket.getaddrinfo(value, None)
    except socket.gaierror as exc:
        raise ClientMailError('connection_failed', f'Cannot resolve {value}.') from exc
    allow_local = bool(getattr(settings, 'WEBMAIL_ALLOW_LOCAL_MAIL_HOSTS', False))
    for info in infos:
        try:
            address = ipaddress.ip_address(info[4][0])
        except ValueError:
            continue
        if (
            address.is_loopback or address.is_link_local or address.is_unspecified
        ) and not allow_local:
            raise ClientMailError(
                'host_blocked',
                'Mail servers on this machine or the local network are not allowed.',
            )
    return value


def _password(account: Any) -> str:
    try:
        value = decrypt(account.encrypted_password)
    except VaultError as exc:
        raise ClientMailError('vault_error', str(exc)) from exc
    if not value:
        raise ClientMailError('auth_failed', 'This account has no saved password.')
    return value


def access_token(account: Any) -> str:
    provider = account.provider
    if not client_providers.is_oauth(provider):
        return ''
    expires = account.oauth_expires_at
    if expires and expires <= timezone.now() + timezone.timedelta(seconds=120):
        try:
            refresh = decrypt(account.oauth_refresh_token)
        except VaultError as exc:
            raise ClientMailError('vault_error', str(exc)) from exc
        if not refresh:
            raise ClientMailError('auth_failed', 'Sign in again to reconnect this account.')
        try:
            tokens = client_providers.refresh_access_token(provider, refresh)
        except client_providers.ProviderError as exc:
            raise ClientMailError(exc.code, exc.message) from exc
        account.oauth_access_token = encrypt(tokens['access_token'])
        account.oauth_refresh_token = encrypt(tokens['refresh_token'])
        account.oauth_expires_at = datetime.fromtimestamp(tokens['expires_at'], tz=UTC)
        account.save(
            update_fields=['oauth_access_token', 'oauth_refresh_token', 'oauth_expires_at']
        )
    try:
        token = decrypt(account.oauth_access_token)
    except VaultError as exc:
        raise ClientMailError('vault_error', str(exc)) from exc
    if not token:
        raise ClientMailError('auth_failed', 'Sign in again to reconnect this account.')
    return token


def _connect(account: Any) -> imaplib.IMAP4:
    host = validate_host(account.imap_host)
    port = int(account.imap_port or 993)
    try:
        if account.imap_security == 'ssl':
            connection = imaplib.IMAP4_SSL(
                host, port, ssl_context=ssl_context(account.imap_insecure), timeout=CONNECT_TIMEOUT
            )
        else:
            connection = imaplib.IMAP4(host, port, timeout=CONNECT_TIMEOUT)
            connection.starttls(ssl_context=ssl_context(account.imap_insecure))
    except ClientMailError:
        raise
    except (socket.gaierror, TimeoutError, OSError) as exc:
        raise ClientMailError('connection_failed', f'Cannot reach {host}:{port} ({exc})') from exc
    except Exception as exc:
        raise ClientMailError('connection_failed', f'IMAP connection failed: {exc}') from exc

    try:
        token = access_token(account)
        if token:
            payload = client_providers.build_xoauth2_string(
                account.username or account.email, token
            )
            status, _ = connection.authenticate('XOAUTH2', lambda _challenge: payload)
            if status != 'OK':
                raise ClientMailError('auth_failed', 'The provider rejected the sign-in.')
        else:
            status, _ = connection.login(account.username or account.email, _password(account))
            if status != 'OK':
                raise ClientMailError(
                    'auth_failed', 'The mail server rejected the email or password.'
                )
    except ClientMailError:
        _logout(connection)
        raise
    except imaplib.IMAP4.error as exc:
        _logout(connection)
        raise ClientMailError('auth_failed', f'IMAP sign-in failed: {exc}') from exc
    except Exception as exc:
        _logout(connection)
        raise ClientMailError('auth_failed', f'IMAP sign-in failed: {exc}') from exc
    return connection


def _logout(connection: Any) -> None:
    with suppress(Exception):
        connection.close()
    with suppress(Exception):
        connection.logout()


def _decode(value: Any) -> str:
    if not value:
        return ''
    try:
        parts = email.header.decode_header(str(value))
    except Exception:
        return str(value)
    out: list[str] = []
    for chunk, charset in parts:
        if isinstance(chunk, bytes):
            try:
                out.append(chunk.decode(charset or 'utf-8', errors='replace'))
            except (LookupError, UnicodeDecodeError):
                out.append(chunk.decode('utf-8', errors='replace'))
        else:
            out.append(chunk)
    return ''.join(out).strip()


def _iso_date(raw: str, fallback: str = '') -> str:
    value = raw or fallback
    if not value:
        return ''
    try:
        parsed = email.utils.parsedate_to_datetime(value)
    except (TypeError, ValueError):
        return ''
    if parsed is None:
        return ''
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=UTC)
    return parsed.astimezone(UTC).isoformat()


def _flags(raw: Any) -> set[str]:
    try:
        values = imaplib.ParseFlags(raw)
    except Exception:
        values = ()
    return {
        value.decode('ascii', errors='replace') if isinstance(value, bytes) else str(value)
        for value in values
    }


def _search_criteria(query: str) -> str:
    safe = re.sub(r'[\x00-\x1f"\\]', ' ', str(query or ''))[:200].strip()
    if not safe:
        return 'ALL'
    return f'(OR SUBJECT "{safe}" FROM "{safe}")'


def test_connection(account: Any) -> dict[str, bool]:
    connection = _connect(account)
    try:
        status, _ = connection.noop()
        if status != 'OK':
            raise ClientMailError('protocol_error', 'The mail server did not answer.')
    finally:
        _logout(connection)
    return {'imap': True}


def list_folders(account: Any) -> list[dict[str, str]]:
    connection = _connect(account)
    try:
        status, data = connection.list()
        if status != 'OK':
            raise ClientMailError('protocol_error', 'The mail server refused to list folders.')
        pattern = re.compile(r'^\((?P<flags>[^)]*)\)\s+(?P<d>"[^"]*"|\S+)\s+(?P<name>.+?)\s*$')
        names: list[str] = []
        for item in data or []:
            if not item:
                continue
            text = item.decode('utf-7', errors='replace') if isinstance(item, bytes) else str(item)
            match = pattern.match(text.strip())
            if not match:
                continue
            name = match.group('name').strip().strip('"')
            if name and name not in names:
                names.append(name)
        if 'INBOX' not in names:
            names.insert(0, 'INBOX')
        return [{'name': name, 'label': name} for name in names]
    finally:
        _logout(connection)


def _select(connection: Any, folder: str, *, readonly: bool = True) -> None:
    status, _ = connection.select(_quote(folder or 'INBOX'), readonly=readonly)
    if status != 'OK':
        raise ClientMailError('folder_error', f'Cannot open folder {folder}.')


def fetch_headers(
    account: Any,
    folder: str = 'INBOX',
    *,
    limit: int = 50,
    offset: int = 0,
    query: str = '',
) -> list[dict[str, Any]]:
    limit = max(1, min(int(limit or 50), MAX_LIMIT))
    offset = max(0, int(offset or 0))
    connection = _connect(account)
    try:
        _select(connection, folder)
        status, data = connection.uid('SEARCH', None, _search_criteria(query))
        if status != 'OK':
            raise ClientMailError('protocol_error', 'The mail server refused the search.')
        uids = (data[0] or b'').split()[::-1]
        page = uids[offset : offset + limit]
        if not page:
            return []
        status, fetched = connection.uid(
            'FETCH',
            b','.join(page),
            '(UID FLAGS RFC822.SIZE INTERNALDATE '
            'BODY.PEEK[HEADER.FIELDS (DATE SUBJECT FROM TO CC MESSAGE-ID)] BODYSTRUCTURE)',
        )
        if status != 'OK':
            raise ClientMailError('protocol_error', 'The mail server refused to fetch messages.')
        rows: list[dict[str, Any]] = []
        for item in fetched or []:
            if not isinstance(item, tuple) or len(item) < 2:
                continue
            try:
                uid_match = re.search(rb'UID (\d+)', item[0])
                uid = uid_match.group(1).decode() if uid_match else ''
                size_match = re.search(rb'RFC822\.SIZE (\d+)', item[0])
                size = int(size_match.group(1)) if size_match else 0
                internal_match = re.search(rb'INTERNALDATE "([^"]+)"', item[0])
                internal = internal_match.group(1).decode() if internal_match else ''
            except Exception:
                continue
            if not uid:
                continue
            try:
                message = email.message_from_bytes(item[1]) if isinstance(item[1], bytes) else None
            except Exception:
                message = None
            if message is None:
                continue
            structure = b''.join(part for part in item[2:] if isinstance(part, bytes)).lower()
            has_attachments = b'"attachment"' in structure or b'filename' in structure
            flags = _flags(item[0])
            from_name, from_address = email.utils.parseaddr(_decode(message.get('From', '')))
            to_addresses = [
                a for _, a in email.utils.getaddresses([_decode(message.get('To', ''))]) if a
            ]
            cc_addresses = [
                a for _, a in email.utils.getaddresses([_decode(message.get('Cc', ''))]) if a
            ]
            rows.append(
                {
                    'uid': uid,
                    'message_id': _decode(message.get('Message-ID', '')),
                    'from_address': from_address,
                    'from_name': from_name,
                    'to_addresses': to_addresses,
                    'cc_addresses': cc_addresses,
                    'subject': _decode(message.get('Subject', '')),
                    'snippet': '',
                    'date': _iso_date(_decode(message.get('Date', '')), internal),
                    'seen': '\\Seen' in flags,
                    'flagged': '\\Flagged' in flags,
                    'answered': '\\Answered' in flags,
                    'has_attachments': has_attachments,
                    'size': size,
                }
            )
        rows.sort(key=lambda row: int(row['uid']), reverse=True)
        return rows
    finally:
        _logout(connection)


def _parts(message: email.message.Message) -> tuple[str, str, list[dict[str, Any]]]:
    text_part, html_part = '', ''
    attachments: list[dict[str, Any]] = []
    if message.is_multipart():
        for part in message.walk():
            if part.get_content_maintype() == 'multipart':
                continue
            disposition = part.get_content_disposition()
            content_type = part.get_content_type()
            try:
                payload = part.get_payload(decode=True) or b''
            except Exception:
                payload = b''
            charset = part.get_content_charset() or 'utf-8'
            if disposition == 'attachment' or (disposition == 'inline' and part.get_filename()):
                attachments.append(
                    {
                        'filename': _decode(part.get_filename()) or 'attachment',
                        'content_type': content_type,
                        'size': len(payload),
                    }
                )
            elif content_type == 'text/plain' and not text_part:
                text_part = payload.decode(charset, errors='replace')
            elif content_type == 'text/html' and not html_part:
                html_part = payload.decode(charset, errors='replace')
    else:
        try:
            payload = message.get_payload(decode=True) or b''
            body = payload.decode(message.get_content_charset() or 'utf-8', errors='replace')
        except Exception:
            body = ''
        if message.get_content_type() == 'text/html':
            html_part = body
        else:
            text_part = body
    return text_part, html_part, attachments


def fetch_body(account: Any, folder: str, uid: str) -> dict[str, Any]:
    connection = _connect(account)
    try:
        _select(connection, folder, readonly=False)
        status, data = connection.uid('FETCH', str(uid).encode(), '(RFC822 FLAGS)')
        if status != 'OK' or not data or not isinstance(data[0], tuple):
            raise ClientMailError('not_found', 'That message no longer exists.')
        try:
            message = email.message_from_bytes(data[0][1])
        except Exception as exc:
            raise ClientMailError('protocol_error', 'The message could not be read.') from exc
        text_part, html_part, attachments = _parts(message)
        with suppress(Exception):
            connection.uid('STORE', str(uid).encode(), '+FLAGS.SILENT', '(\\Seen)')
        return {
            'text': text_part,
            'html': html_part,
            'attachments': attachments,
            'subject': _decode(message.get('Subject', '')),
            'from': _decode(message.get('From', '')),
            'to': _decode(message.get('To', '')),
            'cc': _decode(message.get('Cc', '')),
            'date': _iso_date(_decode(message.get('Date', ''))),
        }
    finally:
        _logout(connection)


def fetch_attachment(account: Any, folder: str, uid: str, name: str) -> tuple[str, str, bytes]:
    connection = _connect(account)
    try:
        _select(connection, folder)
        status, data = connection.uid('FETCH', str(uid).encode(), '(RFC822)')
        if status != 'OK' or not data or not isinstance(data[0], tuple):
            raise ClientMailError('not_found', 'That message no longer exists.')
        message = email.message_from_bytes(data[0][1])
        for part in message.walk():
            if part.get_content_maintype() == 'multipart':
                continue
            filename = _decode(part.get_filename())
            if filename and filename == name:
                payload = part.get_payload(decode=True) or b''
                return part.get_content_type(), filename, payload
        raise ClientMailError('not_found', 'That attachment no longer exists.')
    finally:
        _logout(connection)


def set_flag(account: Any, folder: str, uid: str, flag: str, value: bool) -> bool:
    if flag not in {'\\Seen', '\\Flagged', '\\Answered'}:
        raise ClientMailError('validation', 'That message flag is not supported.')
    connection = _connect(account)
    try:
        _select(connection, folder, readonly=False)
        operation = '+FLAGS.SILENT' if value else '-FLAGS.SILENT'
        status, _ = connection.uid('STORE', str(uid).encode(), operation, f'({flag})')
        return status == 'OK'
    finally:
        _logout(connection)


def move_message(account: Any, folder: str, uid: str, target: str) -> bool:
    destination = _quote(target or 'Archive')
    connection = _connect(account)
    try:
        connection.create(destination)
        _select(connection, folder, readonly=False)
        try:
            status, _ = connection.uid('MOVE', str(uid).encode(), destination)
            if status == 'OK':
                return True
        except Exception:
            pass
        status, _ = connection.uid('COPY', str(uid).encode(), destination)
        if status != 'OK':
            raise ClientMailError('move_failed', 'The mail server refused to copy the message.')
        connection.uid('STORE', str(uid).encode(), '+FLAGS.SILENT', '(\\Deleted)')
        connection.expunge()
        return True
    finally:
        _logout(connection)


def delete_message(account: Any, folder: str, uid: str) -> bool:
    connection = _connect(account)
    try:
        _select(connection, folder, readonly=False)
        status, _ = connection.uid('STORE', str(uid).encode(), '+FLAGS.SILENT', '(\\Deleted)')
        if status != 'OK':
            raise ClientMailError('delete_failed', 'The mail server refused to delete the message.')
        connection.expunge()
        return True
    finally:
        _logout(connection)
