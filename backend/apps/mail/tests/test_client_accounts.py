"""Connected accounts (mail gateway): adding, syncing and using external mailboxes."""

from __future__ import annotations

import json
import os
from unittest.mock import patch

from django.test import override_settings
from django.utils import timezone

from backend.apps.core.tests.mail_base import MailTablesTestCase
from backend.apps.domains.models import Domain
from backend.apps.mail.models import ClientAccount, ClientMessage
from backend.apps.mail.services import client_providers
from backend.apps.mail.services.account_vault import PREFIX, decrypt, encrypt
from backend.apps.mail.services.mailboxes import MailboxService

DOMAIN = 'gateway.scopemail.test'
EMAIL = f'alice@{DOMAIN}'
PASSWORD_VALUE = 'correct-horse-battery'


@override_settings(
    CACHES={'default': {'BACKEND': 'django.core.cache.backends.locmem.LocMemCache'}},
    PASSWORD_HASHERS=['django.contrib.auth.hashers.MD5PasswordHasher'],
)
class ClientAccountTests(MailTablesTestCase):
    def setUp(self) -> None:
        super().setUp()
        Domain.objects.create(name=DOMAIN)
        self.mailbox, self.user = MailboxService.create(DOMAIN, 'alice', PASSWORD_VALUE)
        self.login()

    def login(self) -> None:
        response = self.client.post(
            '/webmail/api/auth/login',
            data=json.dumps({'email': EMAIL, 'password': PASSWORD_VALUE}),
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 200, response.content)

    def api(self, method: str, path: str, data: dict | None = None):
        url = f'/webmail/api{path}'
        if method in ('post', 'put', 'patch'):
            return getattr(self.client, method)(
                url, data=json.dumps(data or {}), content_type='application/json'
            )
        return getattr(self.client, method)(url)

    def make_account(self, user=None, email: str = 'work@example.test') -> ClientAccount:
        return ClientAccount.objects.create(
            user=user or self.user,
            provider='other',
            label='Work',
            email=email,
            username=email,
            imap_host='imap.example.test',
            smtp_host='smtp.example.test',
            encrypted_password=encrypt('app-password'),
        )

    def add_payload(self, **overrides) -> dict:
        return {
            'provider': 'other',
            'label': 'Work',
            'email': 'work@example.test',
            'password': 'app-password',
            'username': 'work@example.test',
            'imap_host': 'imap.example.test',
            'imap_port': 993,
            'imap_security': 'ssl',
            'smtp_host': 'smtp.example.test',
            'smtp_port': 587,
            'smtp_security': 'starttls',
            **overrides,
        }

    def test_vault_round_trip(self) -> None:
        stored = encrypt('secret-value')
        self.assertTrue(stored.startswith(PREFIX))
        self.assertNotIn('secret-value', stored)
        self.assertEqual(decrypt(stored), 'secret-value')

    def test_providers_include_connected_services(self) -> None:
        response = self.api('get', '/mail-gateway/providers')
        self.assertEqual(response.status_code, 200)
        rows = {row['id']: row for row in response.json()}
        self.assertEqual(rows['scopemail']['label'], 'ScopeMail')
        self.assertEqual(rows['scopemail']['imap_host'], 'mail.scopemail.test')
        self.assertIn('gmail', rows)
        self.assertIn('outlook', rows)
        self.assertIn('other', rows)
        self.assertEqual(rows['gmail']['auth'], 'oauth')

    def test_add_account_encrypts_password_and_lists_it(self) -> None:
        with (
            patch('backend.apps.mail.services.client_imap.validate_host', side_effect=lambda v: v),
            patch(
                'backend.apps.mail.services.client_imap.test_connection',
                return_value={'imap': True},
            ),
            patch('backend.apps.mail.services.client_smtp.test_smtp', return_value={'smtp': True}),
        ):
            response = self.api('post', '/mail-gateway/accounts', self.add_payload())
        self.assertEqual(response.status_code, 201, response.content)
        body = response.json()
        self.assertEqual(body['email'], 'work@example.test')
        self.assertFalse(body['managed'])
        self.assertNotIn('password', body)
        account = ClientAccount.objects.get(id=body['id'])
        self.assertTrue(account.encrypted_password.startswith(PREFIX))
        self.assertNotIn('app-password', account.encrypted_password)

        listing = self.api('get', '/mail-gateway/accounts').json()
        self.assertEqual(len(listing), 2)
        self.assertTrue(listing[0]['managed'])
        self.assertEqual(listing[1]['email'], 'work@example.test')

    def test_add_account_rejects_duplicates_and_the_scope_mail_mailbox(self) -> None:
        self.make_account()
        with (
            patch('backend.apps.mail.services.client_imap.validate_host', side_effect=lambda v: v),
            patch(
                'backend.apps.mail.services.client_imap.test_connection',
                return_value={'imap': True},
            ),
            patch('backend.apps.mail.services.client_smtp.test_smtp', return_value={'smtp': True}),
        ):
            duplicate = self.api('post', '/mail-gateway/accounts', self.add_payload())
            local = self.api(
                'post',
                '/mail-gateway/accounts',
                self.add_payload(email=EMAIL, username=EMAIL),
            )
        self.assertEqual(duplicate.status_code, 409)
        self.assertEqual(duplicate.json()['code'], 'already_connected')
        self.assertEqual(local.status_code, 405)
        self.assertEqual(local.json()['code'], 'managed')

    def test_update_and_remove_account(self) -> None:
        account = self.make_account()
        with patch('backend.apps.mail.services.client_imap.validate_host', side_effect=lambda v: v):
            response = self.api(
                'patch',
                f'/mail-gateway/accounts/{account.id}',
                {'label': 'Personal', 'imap_host': 'imap2.example.test'},
            )
        self.assertEqual(response.status_code, 200, response.content)
        self.assertEqual(response.json()['label'], 'Personal')
        account.refresh_from_db()
        self.assertEqual(account.imap_host, 'imap2.example.test')

        removed = self.api('delete', f'/mail-gateway/accounts/{account.id}')
        self.assertEqual(removed.status_code, 200)
        self.assertFalse(ClientAccount.objects.filter(id=account.id).exists())

    def test_test_account_checks_imap_and_smtp(self) -> None:
        account = self.make_account()
        with (
            patch(
                'backend.apps.mail.services.client_imap.test_connection',
                return_value={'imap': True},
            ),
            patch('backend.apps.mail.services.client_smtp.test_smtp', return_value={'smtp': True}),
        ):
            response = self.api('post', f'/mail-gateway/accounts/{account.id}/test')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {'success': True, 'imap': True, 'smtp': True})

    def test_messages_detail_flags_and_sync(self) -> None:
        account = self.make_account()
        row = {
            'uid': '42',
            'message_id': '<m1@example.test>',
            'from_address': 'sender@example.test',
            'from_name': 'Sender',
            'to_addresses': ['work@example.test'],
            'cc_addresses': [],
            'subject': 'Hello there',
            'date': '2026-11-09T10:00:00+00:00',
            'seen': False,
            'flagged': False,
            'answered': False,
            'has_attachments': True,
            'size': 2048,
        }
        with patch('backend.apps.mail.services.client_imap.fetch_headers', return_value=[row]):
            listing = self.api('get', f'/mail-gateway/accounts/{account.id}/messages')
        self.assertEqual(listing.status_code, 200, listing.content)
        cards = listing.json()
        self.assertEqual(len(cards), 1)
        self.assertEqual(cards[0]['subject'], 'Hello there')
        message = ClientMessage.objects.get(id=cards[0]['id'])

        with patch(
            'backend.apps.mail.services.client_imap.fetch_body',
            return_value={
                'text': 'Hello',
                'html': '<p>Hello</p>',
                'attachments': [{'filename': 'a.txt', 'content_type': 'text/plain', 'size': 3}],
                'subject': 'Hello there',
                'from': 'Sender <sender@example.test>',
                'to': 'work@example.test',
                'cc': '',
                'date': '2026-11-09T10:00:00+00:00',
            },
        ):
            detail = self.api('get', f'/mail-gateway/messages/{message.id}')
        self.assertEqual(detail.status_code, 200, detail.content)
        self.assertEqual(detail.json()['html'], '<p>Hello</p>')
        self.assertEqual(detail.json()['attachments'][0]['filename'], 'a.txt')

        with patch('backend.apps.mail.services.client_imap.set_flag', return_value=True) as flag:
            starred = self.api('post', f'/mail-gateway/messages/{message.id}/star')
            read = self.api('post', f'/mail-gateway/messages/{message.id}/read')
        self.assertEqual(starred.status_code, 200)
        self.assertEqual(read.status_code, 200)
        self.assertEqual(flag.call_count, 2)

        with patch('backend.apps.mail.services.client_imap.fetch_headers', return_value=[row]):
            synced = self.api('post', f'/mail-gateway/accounts/{account.id}/sync')
        self.assertEqual(synced.status_code, 200)
        self.assertEqual(synced.json()['synced'], 1)

    def test_send_uses_the_connected_account(self) -> None:
        account = self.make_account()
        with patch(
            'backend.apps.mail.services.client_smtp.send_message',
            return_value='<sent@example.test>',
        ) as send:
            response = self.api(
                'post',
                f'/mail-gateway/accounts/{account.id}/send',
                {'to': ['bob@example.test'], 'subject': 'Hi', 'body_text': 'Hello'},
            )
        self.assertEqual(response.status_code, 200, response.content)
        self.assertTrue(response.json()['success'])
        self.assertEqual(response.json()['message_id'], '<sent@example.test>')
        self.assertEqual(send.call_args.kwargs['subject'], 'Hi')

    def test_accounts_and_messages_of_other_users_are_not_visible(self) -> None:
        other_mailbox, other_user = MailboxService.create(DOMAIN, 'bob', PASSWORD_VALUE)
        other_account = self.make_account(user=other_user, email='bob@example.test')
        other_message = ClientMessage.objects.create(
            account=other_account,
            folder='INBOX',
            uid='7',
            subject='Private',
            date=timezone.now(),
        )
        account_response = self.api('get', f'/mail-gateway/accounts/{other_account.id}/messages')
        message_response = self.api('get', f'/mail-gateway/messages/{other_message.id}')
        delete_response = self.api('delete', f'/mail-gateway/accounts/{other_account.id}')
        self.assertEqual(account_response.status_code, 404)
        self.assertEqual(message_response.status_code, 404)
        self.assertEqual(delete_response.status_code, 404)
        self.assertTrue(ClientAccount.objects.filter(id=other_account.id).exists())

    def test_vacation_for_a_connected_account_is_not_supported(self) -> None:
        account = self.make_account()
        response = self.api('put', f'/mail-gateway/accounts/{account.id}/vacation', {})
        self.assertEqual(response.status_code, 501)

    def test_oauth_url_reports_an_unconfigured_provider(self) -> None:
        with patch.dict(
            os.environ,
            {
                'GMAIL_CLIENT_ID': '',
                'GMAIL_CLIENT_SECRET': '',
                'GMAIL_REDIRECT_URI': '',
            },
        ):
            response = self.api('get', '/mail-gateway/oauth/gmail/url')
        self.assertEqual(response.status_code, 501)
        self.assertEqual(response.json()['code'], 'provider_not_configured')

    def test_oauth_callback_connects_an_account(self) -> None:
        state = client_providers.state_token(self.user.pk, 'gmail')
        tokens = {
            'access_token': 'access-token',
            'refresh_token': 'refresh-token',
            'expires_at': 1900000000,
        }
        with (
            patch.dict(
                os.environ,
                {
                    'GMAIL_CLIENT_ID': 'client',
                    'GMAIL_CLIENT_SECRET': 'secret',
                    'GMAIL_REDIRECT_URI': 'https://mail.example.test/webmail/oauth/callback',
                },
            ),
            patch('backend.apps.mail.services.client_providers.exchange_code', return_value=tokens),
            patch(
                'backend.apps.mail.services.client_providers.user_email',
                return_value='person@gmail.test',
            ),
            patch(
                'backend.apps.mail.services.client_imap.test_connection',
                return_value={'imap': True},
            ),
            patch('backend.apps.mail.services.client_smtp.test_smtp', return_value={'smtp': True}),
        ):
            response = self.api(
                'post',
                '/mail-gateway/oauth/gmail/callback',
                {'code': 'auth-code', 'state': state},
            )
        self.assertEqual(response.status_code, 201, response.content)
        account = ClientAccount.objects.get(email='person@gmail.test')
        self.assertEqual(account.provider, 'gmail')
        self.assertTrue(account.oauth_access_token.startswith(PREFIX))
        self.assertEqual(decrypt(account.oauth_access_token), 'access-token')
