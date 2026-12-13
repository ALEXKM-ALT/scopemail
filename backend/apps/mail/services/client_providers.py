"""Provider presets and OAuth 2.0 for connected mail accounts.

Standard servers use an email address and password (or an app-specific password).
Gmail and Outlook can also use OAuth (XOAUTH2 for IMAP/SMTP), configured with:

  GMAIL_CLIENT_ID / GMAIL_CLIENT_SECRET / GMAIL_REDIRECT_URI
  OUTLOOK_CLIENT_ID / OUTLOOK_CLIENT_SECRET / OUTLOOK_REDIRECT_URI

When those are not set the provider is still offered, with ``oauth_configured`` false,
and the client falls back to an app password.
"""

from __future__ import annotations

import base64
import os
import time
from typing import Any
from urllib.parse import urlencode

import requests
from django.core import signing

OAUTH_TIMEOUT = 20
OAUTH_STATE_SALT = 'webmail-client-oauth'
OAUTH_STATE_MAX_AGE = 900

PROVIDERS: dict[str, dict[str, Any]] = {
    'scopemail': {
        'label': 'ScopeMail',
        'hint': 'Your ScopeMail mailbox. Sign in with the same email and password.',
        'imap_port': 993,
        'imap_security': 'ssl',
        'smtp_port': 587,
        'smtp_security': 'starttls',
        'auth': 'password',
    },
    'gmail': {
        'label': 'Gmail',
        'hint': 'Sign in with Google, or use an App Password from your Google Account.',
        'imap_host': 'imap.gmail.com',
        'imap_port': 993,
        'imap_security': 'ssl',
        'smtp_host': 'smtp.gmail.com',
        'smtp_port': 587,
        'smtp_security': 'starttls',
        'auth': 'oauth',
    },
    'outlook': {
        'label': 'Outlook',
        'hint': 'Sign in with Microsoft, or use an app password from your Microsoft account.',
        'imap_host': 'outlook.office365.com',
        'imap_port': 993,
        'imap_security': 'ssl',
        'smtp_host': 'smtp.office365.com',
        'smtp_port': 587,
        'smtp_security': 'starttls',
        'auth': 'oauth',
    },
    'icloud': {
        'label': 'iCloud',
        'hint': 'Use an app-specific password from appleid.apple.com.',
        'imap_host': 'imap.mail.me.com',
        'imap_port': 993,
        'imap_security': 'ssl',
        'smtp_host': 'smtp.mail.me.com',
        'smtp_port': 587,
        'smtp_security': 'starttls',
        'auth': 'password',
    },
    'yahoo': {
        'label': 'Yahoo',
        'hint': 'Use an app password from your Yahoo account security settings.',
        'imap_host': 'imap.mail.yahoo.com',
        'imap_port': 993,
        'imap_security': 'ssl',
        'smtp_host': 'smtp.mail.yahoo.com',
        'smtp_port': 587,
        'smtp_security': 'starttls',
        'auth': 'password',
    },
    'other': {
        'label': 'Other',
        'hint': 'Any standards-compliant IMAP + SMTP submission server.',
        'imap_host': '',
        'imap_port': 993,
        'imap_security': 'ssl',
        'smtp_host': '',
        'smtp_port': 587,
        'smtp_security': 'starttls',
        'auth': 'password',
    },
}

OAUTH_PROVIDERS: dict[str, dict[str, Any]] = {
    'gmail': {
        'auth_url': 'https://accounts.google.com/o/oauth2/v2/auth',
        'token_url': 'https://oauth2.googleapis.com/token',
        'userinfo_url': 'https://www.googleapis.com/oauth2/v2/userinfo',
        'scopes': ['https://mail.google.com/'],
        'env_prefix': 'GMAIL',
    },
    'outlook': {
        'auth_url': 'https://login.microsoftonline.com/common/oauth2/v2.0/authorize',
        'token_url': 'https://login.microsoftonline.com/common/oauth2/v2.0/token',
        'userinfo_url': 'https://graph.microsoft.com/v1.0/me',
        'scopes': [
            'https://outlook.office.com/IMAP.AccessAsUser.All',
            'https://outlook.office.com/SMTP.Send',
            'offline_access',
        ],
        'env_prefix': 'OUTLOOK',
    },
}


class ProviderError(Exception):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


def preset(provider: str) -> dict[str, Any]:
    value = PROVIDERS.get(provider)
    if value is None:
        raise ProviderError('unknown_provider', 'That email provider is not supported.')
    return dict(value)


def is_oauth(provider: str) -> bool:
    return provider in OAUTH_PROVIDERS


def oauth_config(provider: str) -> dict[str, Any]:
    meta = OAUTH_PROVIDERS.get(provider)
    if meta is None:
        raise ProviderError('oauth_unsupported', 'That provider does not use OAuth.')
    prefix = meta['env_prefix']
    client_id = os.environ.get(f'{prefix}_CLIENT_ID', '')
    client_secret = os.environ.get(f'{prefix}_CLIENT_SECRET', '')
    redirect_uri = os.environ.get(f'{prefix}_REDIRECT_URI', '')
    if not client_id or not client_secret or not redirect_uri:
        raise ProviderError(
            'provider_not_configured',
            f'{meta.get("label", provider)} sign-in is not configured on this server.',
        )
    return {
        'client_id': client_id,
        'client_secret': client_secret,
        'redirect_uri': redirect_uri,
        **meta,
    }


def oauth_configured(provider: str) -> bool:
    try:
        oauth_config(provider)
    except ProviderError:
        return False
    return True


def provider_list(default_host: str = '') -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for key, value in PROVIDERS.items():
        imap_host = value.get('imap_host') or default_host
        smtp_host = value.get('smtp_host') or default_host
        rows.append(
            {
                'id': key,
                'label': value['label'],
                'hint': value['hint'],
                'imap_host': imap_host,
                'imap_port': value['imap_port'],
                'imap_security': value['imap_security'],
                'smtp_host': smtp_host,
                'smtp_port': value['smtp_port'],
                'smtp_security': value['smtp_security'],
                'auth': value['auth'],
                'oauth_configured': is_oauth(key) and oauth_configured(key),
            }
        )
    return rows


def state_token(user_id: object, provider: str) -> str:
    return signing.dumps(
        {'uid': str(user_id), 'provider': provider}, salt=OAUTH_STATE_SALT, compress=True
    )


def read_state(value: str) -> dict[str, str]:
    try:
        data = signing.loads(value, salt=OAUTH_STATE_SALT, max_age=OAUTH_STATE_MAX_AGE)
    except signing.BadSignature as exc:
        raise ProviderError(
            'invalid_state', 'This sign-in link is invalid or has expired.'
        ) from exc
    if not isinstance(data, dict) or not data.get('uid') or not data.get('provider'):
        raise ProviderError('invalid_state', 'This sign-in link is invalid.')
    return {'uid': str(data['uid']), 'provider': str(data['provider'])}


def authorization_url(provider: str, state: str) -> str:
    cfg = oauth_config(provider)
    params = {
        'client_id': cfg['client_id'],
        'redirect_uri': cfg['redirect_uri'],
        'response_type': 'code',
        'scope': ' '.join(cfg['scopes']),
        'access_type': 'offline',
        'prompt': 'consent',
        'state': state,
    }
    return cfg['auth_url'] + '?' + urlencode(params)


def _token_request(provider: str, data: dict[str, str]) -> dict[str, Any]:
    cfg = oauth_config(provider)
    payload = {
        'client_id': cfg['client_id'],
        'client_secret': cfg['client_secret'],
        **data,
    }
    try:
        response = requests.post(cfg['token_url'], data=payload, timeout=OAUTH_TIMEOUT)
    except requests.RequestException as exc:
        raise ProviderError('oauth_failed', f'Sign-in server unreachable: {exc}') from exc
    if response.status_code != 200:
        raise ProviderError(
            'oauth_failed', f'Sign-in failed (the provider answered HTTP {response.status_code}).'
        )
    try:
        return response.json()
    except ValueError as exc:
        raise ProviderError(
            'oauth_failed', 'The sign-in server sent an unreadable answer.'
        ) from exc


def exchange_code(provider: str, code: str) -> dict[str, Any]:
    payload = _token_request(
        provider,
        {
            'grant_type': 'authorization_code',
            'code': code,
            'redirect_uri': oauth_config(provider)['redirect_uri'],
        },
    )
    access = str(payload.get('access_token') or '')
    if not access:
        raise ProviderError('oauth_failed', 'The provider did not return an access token.')
    return {
        'access_token': access,
        'refresh_token': str(payload.get('refresh_token') or ''),
        'expires_at': int(time.time()) + int(payload.get('expires_in') or 3600),
    }


def refresh_access_token(provider: str, refresh_token: str) -> dict[str, Any]:
    payload = _token_request(
        provider, {'grant_type': 'refresh_token', 'refresh_token': refresh_token}
    )
    access = str(payload.get('access_token') or '')
    if not access:
        raise ProviderError('oauth_failed', 'The provider did not return an access token.')
    return {
        'access_token': access,
        'refresh_token': str(payload.get('refresh_token') or refresh_token),
        'expires_at': int(time.time()) + int(payload.get('expires_in') or 3600),
    }


def user_email(provider: str, access_token: str) -> str:
    cfg = oauth_config(provider)
    headers = {'Authorization': f'Bearer {access_token}'}
    try:
        response = requests.get(cfg['userinfo_url'], headers=headers, timeout=OAUTH_TIMEOUT)
    except requests.RequestException as exc:
        raise ProviderError('oauth_failed', f'Could not read the account address: {exc}') from exc
    if response.status_code != 200:
        raise ProviderError('oauth_failed', 'Could not read the account address from the provider.')
    try:
        payload = response.json()
    except ValueError as exc:
        raise ProviderError('oauth_failed', 'The provider sent an unreadable profile.') from exc
    address = str(
        payload.get('email') or payload.get('mail') or payload.get('userPrincipalName') or ''
    )
    if not address:
        raise ProviderError('oauth_failed', 'The provider profile has no email address.')
    return address


def build_xoauth2_string(username: str, access_token: str) -> str:
    raw = f'user={username}\x01auth=Bearer {access_token}\x01\x01'
    return base64.b64encode(raw.encode()).decode()
