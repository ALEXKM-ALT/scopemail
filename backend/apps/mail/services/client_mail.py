"""Connected mail accounts: creation, sync and message operations for the webmail client.

This is the public service the webmail views use. The ScopeMail mailbox itself stays with
``services/webmail.py``; everything here is an outside account (Gmail, Outlook, any
IMAP/SMTP server) the user connected.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import Any

from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.utils import timezone

from backend.apps.accounts.models import MailUser
from backend.apps.mail.models import ClientAccount, ClientMessage
from backend.apps.mail.services import client_imap, client_providers, client_smtp
from backend.apps.mail.services.account_vault import encrypt
from backend.apps.mail.services.client_errors import ClientMailError

MAX_LIMIT = 200


def _iso(value: datetime | None) -> str:
    return value.isoformat() if value else ''


def _parse_date(value: str) -> datetime | None:
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=UTC)
    return parsed


def account_payload(account: ClientAccount) -> dict[str, Any]:
    preset = client_providers.PROVIDERS.get(account.provider, {})
    return {
        'id': str(account.id),
        'email': account.email,
        'label': account.label or account.email,
        'provider': account.provider,
        'provider_label': preset.get('label', 'Other'),
        'imap_host': account.imap_host,
        'imap_port': account.imap_port,
        'imap_security': account.imap_security,
        'smtp_host': account.smtp_host,
        'smtp_port': account.smtp_port,
        'smtp_security': account.smtp_security,
        'is_active': account.is_active,
        'managed': False,
        'last_sync_at': _iso(account.last_sync_at),
        'last_error': account.last_error,
    }


def _clean_email(value: object) -> str:
    address = str(value or '').strip().lower()
    try:
        validate_email(address)
    except ValidationError as exc:
        raise ClientMailError('validation', 'Enter a valid email address.') from exc
    return address


def _port(value: object, default: int) -> int:
    try:
        port = int(value or default)
    except (TypeError, ValueError) as exc:
        raise ClientMailError('validation', 'That port number is not valid.') from exc
    if not 1 <= port <= 65535:
        raise ClientMailError('validation', 'That port number is not valid.')
    return port


def _security(value: object, default: str) -> str:
    choice = str(value or default).lower()
    if choice not in {'ssl', 'starttls'}:
        raise ClientMailError('validation', 'Choose SSL/TLS or STARTTLS.')
    return choice


def _connection_fields(data: dict[str, Any], provider: str) -> dict[str, Any]:
    preset = client_providers.preset(provider)
    imap_host = str(data.get('imap_host') or preset.get('imap_host') or '').strip()
    smtp_host = str(data.get('smtp_host') or preset.get('smtp_host') or '').strip()
    if not imap_host or not smtp_host:
        raise ClientMailError('validation', 'Enter the IMAP and SMTP server addresses.')
    return {
        'imap_host': client_imap.validate_host(imap_host),
        'imap_port': _port(data.get('imap_port'), preset['imap_port']),
        'imap_security': _security(data.get('imap_security'), preset['imap_security']),
        'imap_insecure': bool(data.get('imap_insecure')),
        'smtp_host': client_imap.validate_host(smtp_host),
        'smtp_port': _port(data.get('smtp_port'), preset['smtp_port']),
        'smtp_security': _security(data.get('smtp_security'), preset['smtp_security']),
        'smtp_insecure': bool(data.get('smtp_insecure')),
    }


def create_account(user: MailUser, data: dict[str, Any]) -> ClientAccount:
    provider = str(data.get('provider') or 'other').strip().lower()
    client_providers.preset(provider)
    email = _clean_email(data.get('email'))
    if email == user.email.strip().lower():
        raise ClientMailError(
            'managed', 'Your ScopeMail mailbox is already available; it needs no connection.'
        )
    if ClientAccount.objects.filter(user=user, email=email).exists():
        raise ClientMailError('already_connected', 'That account is already connected.')
    password = str(data.get('password') or '')
    if not password:
        raise ClientMailError('validation', 'Enter the account password or app password.')
    account = ClientAccount(
        user=user,
        provider=provider,
        label=str(data.get('label') or '').strip()[:100],
        email=email,
        username=str(data.get('username') or email).strip()[:254],
        encrypted_password=encrypt(password),
        **_connection_fields(data, provider),
    )
    try:
        client_imap.test_connection(account)
        client_smtp.test_smtp(account)
    except ClientMailError as exc:
        raise ClientMailError(exc.code, _friendly(exc)) from exc
    account.save()
    return account


def update_account(account: ClientAccount, data: dict[str, Any]) -> ClientAccount:
    if 'label' in data:
        account.label = str(data.get('label') or '').strip()[:100]
    if 'username' in data:
        account.username = str(data.get('username') or '').strip()[:254] or account.email
    provider = str(data.get('provider') or account.provider)
    if provider != account.provider:
        client_providers.preset(provider)
        account.provider = provider
    fields = _connection_fields({**account_payload(account), **data}, account.provider)
    for key, value in fields.items():
        setattr(account, key, value)
    password = str(data.get('password') or '')
    if password:
        account.encrypted_password = encrypt(password)
    account.last_error = ''
    account.save()
    return account


def delete_account(account: ClientAccount) -> None:
    account.delete()


def test_account(account: ClientAccount) -> dict[str, bool]:
    result = client_imap.test_connection(account)
    result.update(client_smtp.test_smtp(account))
    return result


def _friendly(exc: ClientMailError) -> str:
    messages = {
        'auth_failed': (
            'Sign-in failed. Check the email address and password '
            '(some providers need an app password).'
        ),
        'connection_failed': (
            'Could not reach the mail server. Check the server address, port and connection.'
        ),
        'host_blocked': 'That mail server address is not allowed.',
        'validation': exc.message,
        'vault_error': exc.message,
    }
    return messages.get(exc.code, exc.message)


def _upsert(account: ClientAccount, folder: str, row: dict[str, Any]) -> ClientMessage:
    message, _ = ClientMessage.objects.update_or_create(
        account=account,
        folder=folder,
        uid=str(row['uid']),
        defaults={
            'message_id': row.get('message_id', '')[:255],
            'from_address': row.get('from_address', '')[:254],
            'from_name': row.get('from_name', '')[:255],
            'to_addresses': row.get('to_addresses') or [],
            'cc_addresses': row.get('cc_addresses') or [],
            'subject': row.get('subject', '')[:998],
            'snippet': row.get('snippet', '')[:300],
            'date': _parse_date(row.get('date', '')),
            'seen': bool(row.get('seen')),
            'flagged': bool(row.get('flagged')),
            'answered': bool(row.get('answered')),
            'has_attachments': bool(row.get('has_attachments')),
            'size': int(row.get('size') or 0),
        },
    )
    return message


def card(message: ClientMessage) -> dict[str, Any]:
    return {
        'id': str(message.id),
        'account_id': str(message.account_id),
        'uid': message.uid,
        'from_address': message.from_address,
        'from_name': message.from_name or message.from_address or '(unknown)',
        'to': message.to_addresses,
        'subject': message.subject,
        'date': _iso(message.date),
        'size': message.size,
        'seen': message.seen,
        'flagged': message.flagged,
        'has_attachments': message.has_attachments,
        'snippet': message.snippet,
    }


def sync_account(account: ClientAccount, folder: str = 'INBOX', limit: int = 100) -> int:
    limit = max(1, min(int(limit or 100), MAX_LIMIT))
    rows = client_imap.fetch_headers(account, folder, limit=limit)
    for row in rows:
        _upsert(account, folder, row)
    account.last_sync_at = timezone.now()
    account.last_error = ''
    account.save(update_fields=['last_sync_at', 'last_error'])
    return len(rows)


def list_folders(account: ClientAccount) -> list[dict[str, str]]:
    return client_imap.list_folders(account)


def list_messages(
    account: ClientAccount,
    *,
    folder: str = 'INBOX',
    limit: int = 50,
    offset: int = 0,
    query: str = '',
) -> list[dict[str, Any]]:
    limit = max(1, min(int(limit or 50), MAX_LIMIT))
    offset = max(0, int(offset or 0))
    rows = client_imap.fetch_headers(account, folder, limit=limit, offset=offset, query=query)
    messages = [_upsert(account, folder, row) for row in rows]
    account.last_sync_at = timezone.now()
    account.save(update_fields=['last_sync_at'])
    return [card(message) for message in messages]


def message_for(account: ClientAccount, message_id: str) -> ClientMessage:
    try:
        value = uuid.UUID(str(message_id))
    except (ValueError, TypeError, AttributeError) as exc:
        raise ClientMailError('not_found', 'That message no longer exists.') from exc
    message = ClientMessage.objects.filter(account=account, id=value).first()
    if message is None:
        raise ClientMailError('not_found', 'That message no longer exists.')
    return message


def message_detail(account: ClientAccount, message_id: str) -> dict[str, Any]:
    message = message_for(account, message_id)
    body = client_imap.fetch_body(account, message.folder, message.uid)
    if not message.seen:
        message.seen = True
        message.save(update_fields=['seen'])
    return {
        **card(message),
        'seen': True,
        'from': message.from_address,
        'to': ', '.join(message.to_addresses),
        'cc': ', '.join(message.cc_addresses),
        'text': body.get('text', ''),
        'html': body.get('html', ''),
        'attachments': body.get('attachments', []),
    }


def attachment(account: ClientAccount, message_id: str, name: str) -> tuple[str, str, bytes]:
    message = message_for(account, message_id)
    return client_imap.fetch_attachment(account, message.folder, message.uid, name)


def set_seen(account: ClientAccount, message_id: str, seen: bool) -> None:
    message = message_for(account, message_id)
    if not client_imap.set_flag(account, message.folder, message.uid, '\\Seen', seen):
        raise ClientMailError('update_failed', 'That message could not be updated.')
    message.seen = seen
    message.save(update_fields=['seen'])


def set_flagged(account: ClientAccount, message_id: str, flagged: bool) -> None:
    message = message_for(account, message_id)
    if not client_imap.set_flag(account, message.folder, message.uid, '\\Flagged', flagged):
        raise ClientMailError('update_failed', 'That message could not be updated.')
    message.flagged = flagged
    message.save(update_fields=['flagged'])


def archive(account: ClientAccount, message_id: str, target: str = 'Archive') -> None:
    message = message_for(account, message_id)
    if not client_imap.move_message(account, message.folder, message.uid, target or 'Archive'):
        raise ClientMailError('move_failed', 'That message could not be archived.')
    message.delete()


def delete(account: ClientAccount, message_id: str) -> None:
    message = message_for(account, message_id)
    if message.folder.lower() == 'trash':
        if not client_imap.delete_message(account, message.folder, message.uid):
            raise ClientMailError('delete_failed', 'That message could not be deleted.')
    elif not client_imap.move_message(account, message.folder, message.uid, 'Trash'):
        raise ClientMailError('move_failed', 'That message could not be moved to Trash.')
    message.delete()


def send(account: ClientAccount, payload: dict[str, Any]) -> dict[str, Any]:
    message_id = client_smtp.send_message(
        account,
        to=payload.get('to'),
        cc=payload.get('cc'),
        bcc=payload.get('bcc'),
        subject=payload.get('subject'),
        body_text=payload.get('body_text') or payload.get('text') or '',
        body_html=payload.get('body_html') or payload.get('html') or '',
        attachments=payload.get('attachments'),
        in_reply_to=payload.get('in_reply_to') or '',
    )
    return {'success': True, 'message_id': message_id}


def connect_oauth(
    user: MailUser,
    provider: str,
    *,
    code: str,
    state: str,
    email: str = '',
    label: str = '',
) -> ClientAccount:
    if not client_providers.is_oauth(provider):
        raise ClientMailError('oauth_unsupported', 'That provider does not use sign-in.')
    if not code:
        raise ClientMailError('validation', 'The sign-in did not return an authorization code.')
    try:
        data = client_providers.read_state(state)
    except client_providers.ProviderError as exc:
        raise ClientMailError(exc.code, exc.message) from exc
    if data['uid'] != str(user.pk) or data['provider'] != provider:
        raise ClientMailError('invalid_state', 'This sign-in link is not for this account.')
    try:
        tokens = client_providers.exchange_code(provider, code)
        address = _clean_email(email) if email else ''
        if not address:
            address = _clean_email(client_providers.user_email(provider, tokens['access_token']))
    except client_providers.ProviderError as exc:
        raise ClientMailError(exc.code, exc.message) from exc
    preset = client_providers.preset(provider)
    account = ClientAccount.objects.filter(user=user, email=address).first()
    fields = {
        'provider': provider,
        'label': (label or address.split('@')[0])[:100],
        'email': address,
        'username': address,
        'imap_host': preset['imap_host'],
        'imap_port': preset['imap_port'],
        'imap_security': preset['imap_security'],
        'smtp_host': preset['smtp_host'],
        'smtp_port': preset['smtp_port'],
        'smtp_security': preset['smtp_security'],
        'encrypted_password': '',
        'oauth_access_token': encrypt(tokens['access_token']),
        'oauth_refresh_token': encrypt(tokens['refresh_token']),
        'oauth_expires_at': datetime.fromtimestamp(tokens['expires_at'], tz=UTC),
        'last_error': '',
    }
    if account is None:
        account = ClientAccount(user=user, **fields)
    else:
        for key, value in fields.items():
            setattr(account, key, value)
    try:
        client_imap.test_connection(account)
        client_smtp.test_smtp(account)
    except ClientMailError as exc:
        raise ClientMailError(exc.code, _friendly(exc)) from exc
    account.save()
    return account
