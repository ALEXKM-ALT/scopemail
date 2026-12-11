"""A small in-memory IMAP mailbox for local previews and design reviews.

This module is loaded only when ``SCOPEMAIL_WEBMAIL_DEMO=1`` is set *and* the
server is running with ``DEBUG`` on. It is never used in production: real mail
always comes from Dovecot through :mod:`imap_reader`.
"""

from __future__ import annotations

import email.policy
import os
from collections import OrderedDict
from collections.abc import Iterator
from contextlib import contextmanager, suppress
from datetime import UTC, datetime, timedelta
from email.message import EmailMessage
from email.utils import format_datetime, make_msgid

FOLDERS = ('INBOX', 'Sent', 'Drafts', 'Archive', 'Trash', 'Junk')
DEMO_EMAIL = 'demo@scopemail.com'
DEMO_PASSWORD = 'ScopeMail-Demo-2026!'
DEMO_RECIPIENT = ('Demo Mailbox', DEMO_EMAIL)
PDF = (
    b'%PDF-1.4\n'
    b'1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n'
    b'2 0 obj<</Type/Pages/Kids[]/Count 0>>endobj\n'
    b'trailer<</Root 1 0 R>>\n'
    b'%%EOF\n'
)
_STATE: dict[str, OrderedDict[int, dict]] | None = None
_NEXT_UID = 200


def enabled() -> bool:
    from django.conf import settings

    return bool(settings.DEBUG) and os.environ.get('SCOPEMAIL_WEBMAIL_DEMO') == '1'


def _clean_folder(name: object) -> str:
    text = str(name or 'INBOX').strip().strip('"')
    return text or 'INBOX'


def _clean_flags(value: str) -> set[str]:
    return {part for part in value.replace('(', '').replace(')', '').split() if part}


def _flags_text(flags: set[str]) -> str:
    return ' '.join(sorted(flags))


def _message(
    folder: str,
    *,
    uid: int,
    sender: tuple[str, str],
    to: tuple[str, str],
    subject: str,
    minutes_ago: int,
    body: str,
    html: str = '',
    seen: bool = True,
    flagged: bool = False,
    attachments: tuple[tuple[str, str, bytes], ...] = (),
) -> tuple[int, dict]:
    msg = EmailMessage()
    msg['From'] = f'{sender[0]} <{sender[1]}>'
    msg['To'] = f'{to[0]} <{to[1]}>'
    msg['Subject'] = subject
    sent = datetime.now(UTC) - timedelta(minutes=minutes_ago)
    msg['Date'] = format_datetime(sent)
    msg['Message-ID'] = make_msgid(domain=sender[1].split('@')[-1])
    msg.set_content(body)
    if html:
        msg.add_alternative(html, subtype='html')
    for filename, content_type, content in attachments:
        maintype, _, subtype = content_type.partition('/')
        msg.add_attachment(
            content,
            maintype=maintype or 'application',
            subtype=subtype or 'octet-stream',
            filename=filename,
        )
    flags = {'\\Seen'} if seen else set()
    if flagged:
        flags.add('\\Flagged')
    return uid, {'raw': msg.as_bytes(policy=email.policy.SMTP), 'flags': flags, 'folder': folder}


def _seed() -> dict[str, OrderedDict[int, dict]]:
    state: dict[str, OrderedDict[int, dict]] = {name: OrderedDict() for name in FOLDERS}

    def put(
        folder: str,
        uid: int,
        sender: tuple[str, str],
        subject: str,
        minutes_ago: int,
        body: str,
        html: str = '',
        **kwargs: object,
    ) -> None:
        state[folder][uid] = _message(
            folder,
            uid=uid,
            sender=sender,
            to=DEMO_RECIPIENT,
            subject=subject,
            minutes_ago=minutes_ago,
            body=body,
            html=html,
            **kwargs,
        )[1]

    put(
        'INBOX',
        110,
        ('ScopeMail', 'hello@scopemail.com'),
        'Welcome to your ScopeMail inbox',
        18,
        'Your mailbox is ready. This preview shows the real webmail interface '
        'with sample mail so you can test every action before connecting a server.',
        '<h1>Welcome to ScopeMail</h1>'
        '<p>Your mailbox is ready. This preview shows the real webmail interface '
        'with sample mail so you can test every action before connecting a server.</p>'
        '<ul><li>Read and search mail</li><li>Star, archive, and delete</li>'
        '<li>Compose and send</li></ul>'
        '<p>— The ScopeMail team</p>',
        seen=False,
        flagged=True,
    )
    put(
        'INBOX',
        109,
        ('Amina Njoroge', 'amina@northstar.co'),
        'Design review: compact inbox',
        46,
        'I have pushed the compact inbox pass. Search, filters, and the action '
        'bar are all in place. Could you review before tomorrow?',
        '<p>I have pushed the compact inbox pass. Search, filters, and the action '
        'bar are all in place.</p><p>Could you review before tomorrow?</p>'
        '<p>Thanks,<br>Amina</p>',
        seen=False,
    )
    put(
        'INBOX',
        108,
        ('ScopeMail Security', 'security@scopemail.com'),
        'New sign-in to your account',
        95,
        'We noticed a new sign-in from Nairobi, Kenya. If this was you, no action is needed.',
        '<p>We noticed a new sign-in from Nairobi, Kenya.</p>'
        '<p><strong>Device:</strong> Chrome on Windows<br>'
        '<strong>Time:</strong> Today, 09:12</p>'
        '<p>If this was you, no action is needed.</p>',
    )
    put(
        'INBOX',
        107,
        ('Billing', 'billing@scopemail.com'),
        'Invoice #1024 is ready',
        210,
        'Your invoice for October is attached. The total is KES 2,500.00.',
        '<p>Your invoice for October is attached.</p>'
        '<p><strong>Total due:</strong> KES 2,500.00</p>',
        attachments=(('invoice-1024.pdf', 'application/pdf', PDF),),
    )
    put(
        'INBOX',
        106,
        ('Project Atlas', 'atlas@northstar.co'),
        'Kickoff notes and next steps',
        300,
        'Here are the notes from the kickoff. The first milestone is the inbox '
        'experience, followed by search and mobile.',
        '<h2>Project Atlas</h2><p>Here are the notes from the kickoff.</p>'
        '<ol><li>Inbox experience</li><li>Search and filters</li>'
        '<li>Mobile polish</li></ol>',
        flagged=True,
    )
    put(
        'INBOX',
        105,
        ('Travel Desk', 'travel@scopemail.com'),
        'Your itinerary for Nairobi',
        720,
        'Your flight and hotel details are attached. Have a good trip.',
        '<p>Your flight and hotel details are attached.</p>'
        '<p><strong>Flight:</strong> KQ 100<br>'
        '<strong>Departure:</strong> 08:40</p>',
        attachments=(('itinerary.pdf', 'application/pdf', PDF),),
    )
    put(
        'INBOX',
        104,
        ('Njeri Kamau', 'njeri@scopemail.com'),
        'Coffee on Friday?',
        1440,
        'Are you free around 10? There is a new place on Ngong Road.',
        '<p>Are you free around 10? There is a new place on Ngong Road.</p>',
    )
    put(
        'INBOX',
        103,
        ('ScopeMail Digest', 'digest@scopemail.com'),
        'Your week in review',
        2880,
        'You received 42 messages and sent 9. Your busiest day was Tuesday.',
        '<p>You received <strong>42 messages</strong> and sent <strong>9</strong>.</p>'
        '<p>Your busiest day was Tuesday.</p>',
    )
    put(
        'INBOX',
        102,
        ('Law Firm LLP', 'contracts@lawfirm.co'),
        'Re: Contract revisions',
        4320,
        'The revised contract is ready for your signature. Please review section 4.',
        '<p>The revised contract is ready for your signature.</p><p>Please review section 4.</p>',
    )
    put(
        'INBOX',
        101,
        ('M-PESA', 'statements@safaricom.co.ke'),
        'Your statement is available',
        5760,
        'Your monthly statement is attached for your records.',
        '<p>Your monthly statement is attached for your records.</p>',
    )
    put(
        'Sent',
        122,
        DEMO_RECIPIENT,
        'Re: Design review: compact inbox',
        30,
        'Reviewed. The hierarchy is much clearer now. Let us ship it.',
        '<p>Reviewed. The hierarchy is much clearer now. Let us ship it.</p>',
    )
    put(
        'Sent',
        121,
        DEMO_RECIPIENT,
        'Kickoff notes',
        280,
        'Thanks everyone. I have added the notes to the project space.',
        '<p>Thanks everyone. I have added the notes to the project space.</p>',
    )
    put(
        'Drafts',
        131,
        DEMO_RECIPIENT,
        'Friday',
        15,
        'Friday works for me. See you at 10.',
    )
    put(
        'Archive',
        141,
        ('GitHub', 'notifications@github.com'),
        '[ALEXKM-ALT/scopemail] New release',
        10080,
        'v0.0.75 is now available. Read the changelog for details.',
        '<p><strong>v0.0.75</strong> is now available.</p><p>Read the changelog for details.</p>',
        flagged=True,
    )
    put(
        'Junk',
        151,
        ('Prize Team', 'winner@example.net'),
        'You have won a prize',
        800,
        'Claim your prize today.',
        '<p>Claim your prize today.</p>',
        seen=False,
    )
    return state


def _state_for(address: str) -> dict[str, OrderedDict[int, dict]]:
    del address
    global _STATE
    if _STATE is None:
        _STATE = _seed()
    return _STATE


def _next_uid() -> int:
    global _NEXT_UID
    _NEXT_UID += 1
    return _NEXT_UID


def _parse_uids(value: str, folder: OrderedDict[int, dict]) -> list[int]:
    text = str(value or '').strip()
    if text in ('', '*'):
        return list(folder)
    found: list[int] = []
    for part in text.split(','):
        part = part.strip()
        if not part:
            continue
        if ':' in part:
            start, _, end = part.partition(':')
            first = 1 if start.strip() in ('', '*') else int(start)
            last = max(folder) if end.strip() in ('', '*') else int(end)
            found.extend(uid for uid in folder if first <= uid <= last)
        else:
            try:
                found.append(int(part))
            except ValueError:
                continue
    return sorted(set(found))


class DemoIMAP:
    """The subset of ``imaplib.IMAP4`` that the webmail reader uses."""

    def __init__(self, address: str, *, folder: str = 'INBOX') -> None:
        self.address = address
        self.folder = _clean_folder(folder)
        self.state = _state_for(address)

    def login(self, user: str, password: str) -> tuple[str, list[bytes]]:
        return 'OK', [b'Demo mailbox ready']

    def list(self, *args: object, **kwargs: object) -> tuple[str, list[bytes]]:
        rows = [
            f'(\\HasNoChildren) "/" "{name}"'.encode() for name in FOLDERS if name in self.state
        ]
        return 'OK', rows

    def select(self, mailbox: str = 'INBOX', readonly: bool = False) -> tuple[str, list[bytes]]:
        name = _clean_folder(mailbox)
        if name not in self.state:
            self.state[name] = OrderedDict()
        self.folder = name
        return 'OK', [str(len(self.state[name])).encode()]

    def status(self, mailbox: str, items: str) -> tuple[str, list[bytes]]:
        name = _clean_folder(mailbox)
        rows = self.state.get(name, {})
        next_uid = max(rows) + 1 if rows else 1
        return 'OK', [f'{name} (UIDVALIDITY 1 UIDNEXT {next_uid})'.encode()]

    def create(self, mailbox: str) -> tuple[str, list[bytes]]:
        name = _clean_folder(mailbox)
        self.state.setdefault(name, OrderedDict())
        return 'OK', [b'Created']

    def noop(self) -> tuple[str, list[bytes]]:
        return 'OK', [b'Demo mailbox ready']

    def logout(self) -> tuple[str, list[bytes]]:
        return 'BYE', [b'Logged out']

    def close(self) -> tuple[str, list[bytes]]:
        return 'OK', [b'Closed']

    def expunge(self) -> tuple[str, list[bytes]]:
        folder = self.state.setdefault(self.folder, OrderedDict())
        for uid in [uid for uid, row in folder.items() if '\\Deleted' in row['flags']]:
            folder.pop(uid, None)
        return 'OK', [b'Expunged']

    def uid(self, command: str, *args: object) -> tuple[str, list[bytes]]:
        command = command.upper()
        folder = self.state.setdefault(self.folder, OrderedDict())
        if command == 'SEARCH':
            criteria = str(args[-1] if args else 'ALL')
            if 'UID ' in criteria:
                uids = _parse_uids(criteria.split('UID ', 1)[1].split()[0], folder)
            else:
                uids = list(folder)
            if 'TEXT ' in criteria:
                needle = criteria.split('TEXT ', 1)[1].strip().strip('"').lower()
                uids = [
                    uid
                    for uid in uids
                    if needle in folder[uid]['raw'].decode('utf-8', 'replace').lower()
                ]
            return 'OK', [' '.join(str(uid) for uid in sorted(uids)).encode()]
        if command == 'FETCH':
            ids = _parse_uids(str(args[0]) if args else '', folder)
            query = str(args[1]) if len(args) > 1 else ''
            rows: list[tuple[bytes, bytes]] = []
            for uid in ids:
                row = folder.get(uid)
                if row is None:
                    continue
                raw = row['raw']
                payload = raw.split(b'\r\n\r\n', 1)[0] if 'HEADER.FIELDS' in query else raw
                meta = (
                    f'{uid} (UID {uid} RFC822.SIZE {len(raw)} FLAGS ({_flags_text(row["flags"])}))'
                ).encode()
                rows.append((meta, payload))
            return 'OK', rows
        if command == 'STORE':
            ids = _parse_uids(str(args[0]) if args else '', folder)
            action = str(args[1]) if len(args) > 1 else ''
            flags = _clean_flags(str(args[2]) if len(args) > 2 else '')
            for uid in ids:
                row = folder.get(uid)
                if row is None:
                    continue
                if action.startswith('+'):
                    row['flags'].update(flags)
                elif action.startswith('-'):
                    row['flags'].difference_update(flags)
                else:
                    row['flags'] = set(flags)
            return 'OK', [b'Updated']
        if command == 'COPY':
            ids = _parse_uids(str(args[0]) if args else '', folder)
            target = _clean_folder(str(args[1]) if len(args) > 1 else 'Archive')
            target_folder = self.state.setdefault(target, OrderedDict())
            for uid in ids:
                row = folder.get(uid)
                if row is not None:
                    target_folder[_next_uid()] = {
                        'raw': row['raw'],
                        'flags': set(row['flags']),
                        'folder': target,
                    }
            return 'OK', [b'Copied']
        return 'OK', [b'']


@contextmanager
def demo_session(
    address: str, *, writable: bool = False, folder: str = 'INBOX'
) -> Iterator[DemoIMAP]:
    del writable
    client = DemoIMAP(address, folder=folder)
    try:
        yield client
    finally:
        with suppress(Exception):
            client.logout()


def send_message(user: object, mailbox: object, payload: dict) -> dict:
    recipient_values = []
    for field in ('to', 'cc', 'bcc'):
        value = payload.get(field)
        if isinstance(value, str):
            recipient_values.extend(
                part.strip() for part in value.replace(';', ',').split(',') if part.strip()
            )
        elif isinstance(value, list | tuple):
            recipient_values.extend(str(part).strip() for part in value if str(part).strip())
    sender = str(getattr(user, 'email', 'demo@scopemail.com'))
    local_part = getattr(mailbox, 'local_part', '')
    domain = getattr(getattr(mailbox, 'domain', None), 'name', '')
    address = f'{local_part}@{domain}' if local_part and domain else sender
    message_uid = _next_uid()
    _state_for(address)['Sent'][message_uid] = _message(
        'Sent',
        uid=message_uid,
        sender=DEMO_RECIPIENT,
        to=(
            ', '.join(recipient_values) or 'Undisclosed recipients',
            recipient_values[0] if recipient_values else sender,
        ),
        subject=str(payload.get('subject') or '(no subject)'),
        minutes_ago=0,
        body=str(payload.get('body_text') or payload.get('text') or ''),
        html=str(payload.get('body_html') or payload.get('html') or ''),
        seen=True,
    )[1]
    return {
        'success': True,
        'message_id': f'demo-{message_uid}',
        'recipients': recipient_values,
    }
