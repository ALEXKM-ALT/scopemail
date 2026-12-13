"""Session-backed webmail API: login, inbox, message actions and sending."""

from __future__ import annotations

import base64
import json
import os
import time
from email.message import EmailMessage
from unittest.mock import patch

from django.test import override_settings

from backend.apps.core.tests.mail_base import MailTablesTestCase
from backend.apps.domains.models import Domain
from backend.apps.mail.services import imap_reader
from backend.apps.mail.services.mailboxes import MailboxService
from backend.apps.mail.services.messages import Receipt
from backend.apps.mail.tests.fake_imap import PASSWORD, FakeStore, message

DOMAIN = 'webmail.scopemail.test'
EMAIL = f'alice@{DOMAIN}'
PASSWORD_VALUE = 'correct-horse-battery'


@override_settings(
    CACHES={'default': {'BACKEND': 'django.core.cache.backends.locmem.LocMemCache'}},
    PASSWORD_HASHERS=['django.contrib.auth.hashers.MD5PasswordHasher'],
)
class WebmailTests(MailTablesTestCase):
    def setUp(self) -> None:
        Domain.objects.create(name=DOMAIN)
        self.mailbox, self.user = MailboxService.create(DOMAIN, 'alice', PASSWORD_VALUE)
        self.store = FakeStore()
        imap = patch.object(imap_reader.imaplib, 'IMAP4_SSL', side_effect=self.store.client)
        imap.start()
        self.addCleanup(imap.stop)
        env = patch.dict(os.environ, {'DOVECOT_MASTER_PASSWORD': PASSWORD})
        env.start()
        self.addCleanup(env.stop)
        self.store.deliver(EMAIL, message('Welcome', 'Hello there', to=EMAIL))
        self.uid = self.store.deliver(EMAIL, message('Your code', 'Your code is 123456', to=EMAIL))
        self.login()

    def login(self, password: str = PASSWORD_VALUE) -> None:
        response = self.client.post(
            '/webmail/api/auth/login',
            data=json.dumps({'email': EMAIL, 'password': password}),
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 200, response.content)

    def api(self, method: str, path: str, data: dict | None = None):
        url = f'/webmail/api{path}'
        if method in ('post', 'put', 'patch'):
            return getattr(self.client, method)(
                url,
                data=json.dumps(data or {}),
                content_type='application/json',
            )
        return getattr(self.client, method)(url)

    def test_login_returns_session_marker_and_profile(self) -> None:
        response = self.api('get', '/account/me')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['email'], EMAIL)
        self.assertIn('sessionid', self.client.cookies)

    def test_csrf_endpoint_sets_cookie_and_token(self) -> None:
        response = self.client.get('/webmail/api/auth/csrf')
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['csrf_token'])
        self.assertIn('csrftoken', response.cookies)

    def test_csrf_token_authorises_a_login(self) -> None:
        client = self.client_class(enforce_csrf_checks=True)
        token_response = client.get('/webmail/api/auth/csrf')
        token = token_response.json()['csrf_token']
        response = client.post(
            '/webmail/api/auth/login',
            data=json.dumps({'email': EMAIL, 'password': PASSWORD_VALUE}),
            content_type='application/json',
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(response.status_code, 200, response.content)

    def test_idle_expiry_returns_json_for_the_api(self) -> None:
        session = self.client.session
        session['last_activity'] = time.time() - 4000
        session.save()
        response = self.api('get', '/account/me')
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response['Content-Type'], 'application/json')
        self.assertEqual(response.json()['code'], 'session_expired')

    def test_staff_logins_are_rejected(self) -> None:
        self.user.is_staff = True
        self.user.save(update_fields=['is_staff'])
        response = self.client.post(
            '/webmail/api/auth/login',
            data=json.dumps({'email': EMAIL, 'password': PASSWORD_VALUE}),
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.json()['code'], 'use_console')

    def test_inbox_lists_messages_with_sender_and_flags(self) -> None:
        response = self.api('get', f'/mail-gateway/accounts/{self.mailbox.id}/messages')
        self.assertEqual(response.status_code, 200)
        rows = response.json()
        self.assertEqual([row['subject'] for row in rows], ['Your code', 'Welcome'])
        self.assertEqual(rows[0]['from_name'], 'Service')
        self.assertEqual(rows[0]['from_address'], 'no-reply@service.example')
        self.assertFalse(rows[0]['has_attachments'])

    def test_folders_and_message_detail(self) -> None:
        folders = self.api('get', f'/mail-gateway/accounts/{self.mailbox.id}/folders')
        self.assertEqual(folders.status_code, 200)
        self.assertIn('INBOX', [row['name'] for row in folders.json()])

        listing = self.api('get', f'/mail-gateway/accounts/{self.mailbox.id}/messages').json()
        response = self.api('get', f'/mail-gateway/messages/{listing[0]["id"]}')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['subject'], 'Your code')
        self.assertIn('123456', response.json()['text'])

    def test_read_star_and_delete(self) -> None:
        listing = self.api('get', f'/mail-gateway/accounts/{self.mailbox.id}/messages').json()
        message_id = listing[0]['id']
        read = self.api('post', f'/mail-gateway/messages/{message_id}/read')
        star = self.api('post', f'/mail-gateway/messages/{message_id}/star')
        self.assertEqual(read.status_code, 200)
        self.assertEqual(star.status_code, 200)
        refreshed = self.api('get', f'/mail-gateway/accounts/{self.mailbox.id}/messages').json()
        self.assertTrue(refreshed[0]['seen'])
        self.assertTrue(refreshed[0]['flagged'])
        deleted = self.client.delete(f'/webmail/api/mail-gateway/messages/{message_id}')
        self.assertEqual(deleted.status_code, 200)
        remaining = self.api('get', f'/mail-gateway/accounts/{self.mailbox.id}/messages').json()
        self.assertEqual(len(remaining), 1)

    def test_attachment_download(self) -> None:
        raw = EmailMessage()
        raw['From'] = 'sender@example.net'
        raw['To'] = EMAIL
        raw['Subject'] = 'With file'
        raw.set_content('Attached.')
        raw.add_attachment(b'hello', maintype='text', subtype='plain', filename='note.txt')
        self.store.deliver(EMAIL, raw.as_bytes())
        listing = self.api('get', f'/mail-gateway/accounts/{self.mailbox.id}/messages').json()
        message_id = listing[0]['id']
        detail = self.api('get', f'/mail-gateway/messages/{message_id}').json()
        self.assertEqual(detail['attachments'][0]['filename'], 'note.txt')
        response = self.client.get(
            f'/webmail/api/mail-gateway/messages/{message_id}/attachments/note.txt'
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content, b'hello')
        self.assertIn('attachment', response['Content-Disposition'])

    def test_archive_and_unsupported_settings(self) -> None:
        listing = self.api('get', f'/mail-gateway/accounts/{self.mailbox.id}/messages').json()
        message_id = listing[0]['id']
        response = self.api('post', f'/mail-gateway/messages/{message_id}/archive')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            self.api('get', f'/mail-gateway/accounts/{self.mailbox.id}/vacation').status_code,
            200,
        )
        self.assertEqual(
            self.api('get', f'/mail-gateway/accounts/{self.mailbox.id}/forwarding').status_code,
            200,
        )
        self.assertEqual(
            self.api('put', f'/mail-gateway/accounts/{self.mailbox.id}/vacation', {}).status_code,
            501,
        )

    def test_send_passes_attachments(self) -> None:
        payload = {
            'to': ['bob@example.net'],
            'cc': [],
            'bcc': [],
            'subject': 'Files',
            'body_text': 'See attached.',
            'body_html': '<p>See attached.</p>',
            'attachments': [
                {
                    'filename': 'note.txt',
                    'content_type': 'text/plain',
                    'content': base64.b64encode(b'hello').decode(),
                }
            ],
        }
        receipt = Receipt('<id@example.net>', 1)
        target = 'backend.apps.mail.services.webmail.MessageService.send'
        with patch(target, return_value=receipt) as send:
            response = self.api('post', f'/mail-gateway/accounts/{self.mailbox.id}/send', payload)
        self.assertEqual(response.status_code, 200)
        request = send.call_args.args[0]
        self.assertEqual(request.to, ('bob@example.net',))
        self.assertEqual(request.attachments[0].filename, 'note.txt')
        self.assertEqual(request.attachments[0].content, b'hello')

    def test_sessions_cannot_be_revoked_across_accounts(self) -> None:
        listing = self.api('get', '/account/sessions').json()
        self.assertEqual(len(listing), 1)
        self.assertTrue(listing[0]['current'])
        MailboxService.create(DOMAIN, 'bob', PASSWORD_VALUE)
        other = self.client_class()
        response = other.post(
            '/webmail/api/auth/login',
            data=json.dumps({'email': f'bob@{DOMAIN}', 'password': PASSWORD_VALUE}),
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 200, response.content)
        response = other.delete(f'/webmail/api/account/sessions/{listing[0]["key"]}')
        self.assertEqual(response.status_code, 404)
        self.assertEqual(self.api('get', '/account/me').status_code, 200)

    def test_unauthenticated_and_unknown_endpoints_are_json(self) -> None:
        self.client.logout()
        response = self.api('get', '/account/me')
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()['code'], 'not_authenticated')
        self.login()
        response = self.client.get('/webmail/api/does-not-exist')
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response['Content-Type'], 'application/json')
