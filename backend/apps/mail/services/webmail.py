"""Session-backed mailbox operations for the ScopeMail webmail client."""

from __future__ import annotations

import base64
import binascii
import os
from typing import Any

from backend.apps.accounts.models import MailUser
from backend.apps.mail.models import Mailbox
from backend.apps.mail.services import imap_reader
from backend.apps.mail.services.mailboxes import MailboxError, MailboxService, split_address
from backend.apps.mail.services.messages import (
    MessageService,
    OutgoingAttachment,
    SendingKey,
    SendRefused,
    SendRequest,
)

DEFAULT_FOLDER = 'INBOX'
ARCHIVE_FOLDER = 'Archive'
MAX_MESSAGE_REQUEST = 200


class WebmailError(Exception):
    def __init__(self, message: str, status: int = 400) -> None:
        super().__init__(message)
        self.message = message
        self.status = status


def mailbox_for(user: MailUser) -> Mailbox | None:
    try:
        local, domain = split_address(user.email)
    except MailboxError:
        return None
    return (
        Mailbox.objects.select_related('domain')
        .filter(local_part=local, domain__name=domain)
        .first()
    )


def account_payload(user: MailUser, mailbox: Mailbox) -> dict[str, Any]:
    host = os.environ.get('MAIL_HOSTNAME', '')
    return {
        'id': str(mailbox.id),
        'email': user.email,
        'label': user.full_name or 'ScopeMail',
        'provider': 'scopemail',
        'provider_label': 'ScopeMail',
        'imap_host': host,
        'imap_port': 993,
        'smtp_host': host,
        'smtp_port': 587,
        'is_active': user.is_active,
    }


def _encode_id(folder: str, uid: int) -> str:
    raw = f'{folder}\x00{uid}'.encode()
    return base64.urlsafe_b64encode(raw).decode().rstrip('=')


def _decode_id(value: str) -> tuple[str, int]:
    try:
        padded = value + '=' * (-len(value) % 4)
        folder, uid = base64.urlsafe_b64decode(padded).decode().split('\x00', 1)
        number = int(uid)
    except (ValueError, UnicodeDecodeError, binascii.Error) as exc:
        raise WebmailError('That message id is not valid.', 404) from exc
    if not folder or number < 1:
        raise WebmailError('That message id is not valid.', 404)
    return folder, number


def message_id(folder: str, uid: int) -> str:
    return _encode_id(folder, uid)


def _card(summary: imap_reader.Summary, account_id: str, folder: str) -> dict[str, Any]:
    return {
        'id': message_id(folder, summary.uid),
        'account_id': account_id,
        'uid': summary.uid,
        'from_address': summary.sender,
        'from_name': summary.sender_name or summary.sender or '(unknown)',
        'to': list(summary.to),
        'subject': summary.subject,
        'date': summary.date,
        'size': summary.size,
        'seen': summary.seen,
        'flagged': summary.flagged,
        'has_attachments': summary.has_attachments,
        'snippet': '',
    }


def list_folders(mailbox: Mailbox) -> list[dict[str, str]]:
    try:
        names = imap_reader.list_folders(MailboxService.address_for(mailbox))
    except imap_reader.ReaderError as exc:
        raise WebmailError(str(exc), 503) from exc
    return [{'name': name, 'label': name} for name in names]


def list_messages(
    mailbox: Mailbox,
    *,
    folder: str = DEFAULT_FOLDER,
    limit: int = 50,
    offset: int = 0,
    query: str = '',
) -> list[dict[str, Any]]:
    limit = max(1, min(int(limit or 50), MAX_MESSAGE_REQUEST))
    offset = max(0, int(offset or 0))
    address = MailboxService.address_for(mailbox)
    try:
        found = imap_reader.list_messages(
            address,
            limit=limit,
            offset=offset,
            folder=folder or DEFAULT_FOLDER,
            query=query or '',
        )
    except imap_reader.ReaderError as exc:
        raise WebmailError(str(exc), 503) from exc
    cards = []
    for summary in found:
        cards.append(_card(summary, str(mailbox.id), folder or DEFAULT_FOLDER))
    return cards


def message_detail(mailbox: Mailbox, value: str) -> dict[str, Any]:
    folder, uid = _decode_id(value)
    address = MailboxService.address_for(mailbox)
    try:
        found = imap_reader.get_message(address, uid, folder=folder)
    except imap_reader.ReaderError as exc:
        raise WebmailError(str(exc), 503) from exc
    if found is None:
        raise WebmailError('That message no longer exists.', 404)
    return {
        'id': value,
        'account_id': str(mailbox.id),
        'uid': uid,
        'from_address': found.summary.sender,
        'from_name': found.summary.sender_name or found.summary.sender or '(unknown)',
        'from': found.summary.sender,
        'to': ', '.join(found.summary.to),
        'cc': ', '.join(found.cc),
        'subject': found.summary.subject,
        'date': found.summary.date,
        'size': found.summary.size,
        'seen': found.summary.seen,
        'flagged': found.summary.flagged,
        'has_attachments': bool(found.attachments),
        'text': found.text,
        'html': found.html,
        'attachments': [
            {
                'filename': attachment.filename or 'attachment',
                'content_type': attachment.content_type,
                'size': attachment.size,
            }
            for attachment in found.attachments
        ],
    }


def attachment(mailbox: Mailbox, value: str, name: str) -> tuple[str, str, bytes]:
    folder, uid = _decode_id(value)
    address = MailboxService.address_for(mailbox)
    try:
        found = imap_reader.get_message(address, uid, folder=folder)
    except imap_reader.ReaderError as exc:
        raise WebmailError(str(exc), 503) from exc
    if found is None:
        raise WebmailError('That message no longer exists.', 404)
    for item in found.attachments:
        if (item.filename or 'attachment') == name:
            return item.content_type, item.filename or name, item.content
    raise WebmailError('That attachment no longer exists.', 404)


def set_seen(mailbox: Mailbox, value: str, seen: bool) -> None:
    folder, uid = _decode_id(value)
    try:
        ok = imap_reader.mark_seen(
            MailboxService.address_for(mailbox), uid, seen=seen, folder=folder
        )
    except imap_reader.ReaderError as exc:
        raise WebmailError(str(exc), 503) from exc
    if not ok:
        raise WebmailError('That message could not be updated.', 502)


def set_flagged(mailbox: Mailbox, value: str, flagged: bool) -> None:
    folder, uid = _decode_id(value)
    try:
        ok = imap_reader.mark_flagged(
            MailboxService.address_for(mailbox), uid, flagged=flagged, folder=folder
        )
    except imap_reader.ReaderError as exc:
        raise WebmailError(str(exc), 503) from exc
    if not ok:
        raise WebmailError('That message could not be updated.', 502)


def delete_message(mailbox: Mailbox, value: str) -> None:
    folder, uid = _decode_id(value)
    address = MailboxService.address_for(mailbox)
    try:
        if folder.lower() == 'trash':
            ok = imap_reader.delete_message(address, uid, folder=folder)
        else:
            ok = imap_reader.move_message(address, uid, folder=folder, target='Trash')
    except imap_reader.ReaderError as exc:
        raise WebmailError(str(exc), 503) from exc
    if not ok:
        raise WebmailError('That message could not be deleted.', 502)


def archive_message(mailbox: Mailbox, value: str, target: str = ARCHIVE_FOLDER) -> None:
    folder, uid = _decode_id(value)
    try:
        ok = imap_reader.move_message(
            MailboxService.address_for(mailbox),
            uid,
            folder=folder,
            target=target or ARCHIVE_FOLDER,
        )
    except imap_reader.ReaderError as exc:
        raise WebmailError(str(exc), 503) from exc
    if not ok:
        raise WebmailError('That message could not be archived.', 502)


def _addresses(value: object) -> tuple[str, ...]:
    if isinstance(value, str):
        items = value.replace(';', ',').split(',')
    elif isinstance(value, list | tuple):
        items = [str(item) for item in value]
    else:
        items = []
    return tuple(item.strip() for item in items if item.strip())


def _attachments(value: object) -> tuple[OutgoingAttachment, ...]:
    if not isinstance(value, list):
        return ()
    attachments: list[OutgoingAttachment] = []
    for item in value:
        if not isinstance(item, dict):
            raise WebmailError('An attachment is not valid.')
        encoded = str(item.get('content') or '')
        if encoded.startswith('data:') and ',' in encoded:
            encoded = encoded.split(',', 1)[1]
        try:
            content = base64.b64decode(encoded, validate=True)
        except (ValueError, binascii.Error) as exc:
            raise WebmailError('An attachment is not valid.') from exc
        attachments.append(
            OutgoingAttachment(
                filename=str(item.get('filename') or 'attachment'),
                content_type=str(item.get('content_type') or 'application/octet-stream'),
                content=content,
            )
        )
    return tuple(attachments)


def send_message(
    user: MailUser,
    mailbox: Mailbox,
    payload: dict[str, Any],
) -> dict[str, Any]:
    from . import demo

    if demo.enabled():
        return demo.send_message(user, mailbox, payload)
    sender = user.email
    request = SendRequest(
        sender=sender,
        to=_addresses(payload.get('to')),
        cc=_addresses(payload.get('cc')),
        bcc=_addresses(payload.get('bcc')),
        reply_to=None,
        subject=str(payload.get('subject') or ''),
        text=str(payload.get('body_text') or payload.get('text') or ''),
        html=str(payload.get('body_html') or payload.get('html') or ''),
        attachments=_attachments(payload.get('attachments')),
    )
    key = SendingKey(
        key_id=f'webmail:{user.pk}',
        allowed_senders=(sender,),
        daily_recipients=None,
    )
    try:
        receipt = MessageService.send(request, key)
    except SendRefused as exc:
        raise WebmailError(exc.message, exc.status) from exc
    body: dict[str, Any] = {
        'success': True,
        'message_id': receipt.message_id,
        'recipients': receipt.recipients,
    }
    if receipt.pending_id:
        body['pending'] = True
        body['detail'] = 'Your message is waiting for approval.'
    return body
