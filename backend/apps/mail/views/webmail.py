"""JSON API and SPA shell for the ScopeMail webmail client.

The client is served from ``/webmail/`` and talks to ``/webmail/api/`` on the
same origin. Authentication is the ordinary Django session, so the browser
sends the session cookie; every unsafe request also carries the CSRF token the
client reads from ``/webmail/api/auth/csrf``.
"""

from __future__ import annotations

import json
import os
import time
import uuid
from collections.abc import Callable
from functools import wraps
from pathlib import Path
from typing import Any

from django.conf import settings
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.sessions.models import Session
from django.core.cache import cache
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.utils import timezone
from django.utils.http import content_disposition_header
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from backend.apps.accounts.services.client_ip import client_ip
from backend.apps.core.platform.services.audit import AuditService
from backend.apps.mail.models import ClientAccount, ClientMessage, Mailbox
from backend.apps.mail.services import client_mail, client_providers, imap_reader, webmail
from backend.apps.mail.services.client_errors import ClientMailError
from backend.apps.mail.services.mailboxes import MailboxError, MailboxService

LOGIN_RATE_MAX = 10
LOGIN_RATE_WINDOW = 300
CLIENT_ERROR_STATUS = {
    'validation': 400,
    'auth_failed': 400,
    'connection_failed': 400,
    'host_blocked': 400,
    'vault_error': 400,
    'oauth_failed': 400,
    'invalid_state': 400,
    'oauth_unsupported': 400,
    'unknown_provider': 400,
    'already_connected': 409,
    'managed': 405,
    'provider_not_configured': 501,
    'not_found': 404,
    'send_failed': 502,
    'protocol_error': 502,
    'folder_error': 502,
    'move_failed': 502,
    'delete_failed': 502,
    'update_failed': 502,
}

LOGIN_RATE_MAX = 10
LOGIN_RATE_WINDOW = 300


def _json(data: Any, status: int = 200) -> JsonResponse:
    response = JsonResponse(data, status=status, safe=not isinstance(data, list))
    response['Cache-Control'] = 'no-store'
    return response


def _error(message: str, status: int, code: str = '') -> JsonResponse:
    body: dict[str, Any] = {'detail': message, 'error': message}
    if code:
        body['code'] = code
    return _json(body, status)


def _body(request: HttpRequest) -> dict[str, Any]:
    try:
        data = json.loads(request.body or b'{}')
    except (ValueError, UnicodeDecodeError) as exc:
        raise webmail.WebmailError('The request body is not valid JSON.') from exc
    if not isinstance(data, dict):
        raise webmail.WebmailError('The request body must be a JSON object.')
    return data


def _login_rate_key(request: HttpRequest) -> str:
    return f'webmail_login_rate:{client_ip(request)}'


def _user_payload(user: Any) -> dict[str, Any]:
    name = (user.full_name or '').strip()
    first, _, last = name.partition(' ')
    return {
        'id': str(user.pk),
        'email': user.email,
        'full_name': name,
        'first_name': first,
        'last_name': last,
    }


def _mailbox(request: HttpRequest) -> Mailbox:
    return request.webmail_mailbox


def _client_account(request: HttpRequest, account_id: str) -> ClientAccount | None:
    try:
        value = uuid.UUID(str(account_id))
    except (ValueError, TypeError, AttributeError):
        return None
    return ClientAccount.objects.filter(id=value, user=request.user).first()


def _client_message(request: HttpRequest, message_id: str) -> ClientMessage | None:
    try:
        value = uuid.UUID(str(message_id))
    except (ValueError, TypeError, AttributeError):
        return None
    return (
        ClientMessage.objects.select_related('account')
        .filter(id=value, account__user=request.user)
        .first()
    )


def _is_local(account_id: str, request: HttpRequest) -> bool:
    return account_id == str(_mailbox(request).id)


def _default_mail_host(request: HttpRequest) -> str:
    host = os.environ.get('MAIL_HOSTNAME', '')
    if host:
        return host
    try:
        return request.get_host().split(':')[0]
    except Exception:
        return ''


def _client_error_response(exc: ClientMailError) -> JsonResponse:
    status = CLIENT_ERROR_STATUS.get(exc.code, 400)
    return _error(exc.message, status, exc.code)


def webmail_api(view: Callable[..., HttpResponse]) -> Callable[..., HttpResponse]:
    @wraps(view)
    def wrapper(request: HttpRequest, *args: Any, **kwargs: Any) -> HttpResponse:
        user = getattr(request, 'user', None)
        if user is None or not user.is_authenticated:
            return _error('Sign in to read your mail.', 401, 'not_authenticated')
        if user.is_staff or user.is_superuser:
            return _error('Console accounts sign in at the admin console.', 403, 'use_console')
        mailbox = webmail.mailbox_for(user)
        if mailbox is None:
            return _error('This login has no mailbox.', 403, 'no_mailbox')
        request.webmail_mailbox = mailbox
        try:
            return view(request, *args, **kwargs)
        except webmail.WebmailError as exc:
            return _error(exc.message, exc.status)
        except ClientMailError as exc:
            return _client_error_response(exc)
        except MailboxError as exc:
            return _error(str(exc), 400)
        except imap_reader.ReaderError as exc:
            return _error(str(exc), 503)

    return wrapper


@require_GET
@ensure_csrf_cookie
def csrf_token(request: HttpRequest) -> JsonResponse:
    from django.middleware.csrf import get_token

    return _json({'csrf_token': get_token(request)})


@require_GET
def demo_login(request: HttpRequest) -> JsonResponse:
    from backend.apps.mail.services import demo

    if not demo.enabled():
        return _json({'enabled': False})
    return _json(
        {
            'enabled': True,
            'email': demo.DEMO_EMAIL,
            'password': demo.DEMO_PASSWORD,
            'label': 'Preview mailbox',
        }
    )


@require_POST
def login_view(request: HttpRequest) -> JsonResponse:
    rate_key = _login_rate_key(request)
    attempts = cache.get(rate_key, 0)
    if attempts >= LOGIN_RATE_MAX:
        return _error('Too many attempts. Please wait a minute and try again.', 429, 'rate_limited')

    try:
        data = _body(request)
    except webmail.WebmailError as exc:
        return _error(exc.message, exc.status)

    email = str(data.get('email') or '').strip().lower()
    password = str(data.get('password') or '')
    if not email or not password:
        return _error('Enter your email address and password.', 400, 'missing_credentials')

    user = authenticate(request, username=email, password=password)
    if user is None:
        cache.set(rate_key, attempts + 1, LOGIN_RATE_WINDOW)
        AuditService.record(
            'webmail_login_failed',
            user=email,
            detail=f'IP: {client_ip(request)}',
            severity='warn',
        )
        return _error('Incorrect email or password. Try again.', 401, 'invalid_credentials')

    if user.is_staff or user.is_superuser:
        return _error(
            'Console accounts sign in at the admin console, not in webmail.',
            403,
            'use_console',
        )

    mailbox = webmail.mailbox_for(user)
    if mailbox is None:
        return _error('This login does not have a mailbox.', 403, 'no_mailbox')

    cache.delete(rate_key)
    request.session.cycle_key()
    login(request, user)
    request.session['webmail'] = True
    request.session['webmail_user_agent'] = request.headers.get('User-Agent', '')[:200]
    request.session['last_activity'] = time.time()
    AuditService.record(
        'webmail_login_success',
        user=user.email,
        detail=f'IP: {client_ip(request)}',
        severity='info',
    )
    return _json({'token': 'session', 'user': _user_payload(user)})


@require_POST
def logout_view(request: HttpRequest) -> HttpResponse:
    user = getattr(request, 'user', None)
    if user is not None and user.is_authenticated:
        AuditService.record(
            'webmail_logout',
            user=user.email,
            detail=f'IP: {client_ip(request)}',
            severity='info',
        )
    logout(request)
    return _json({'ok': True})


@require_GET
@webmail_api
def me(request: HttpRequest) -> JsonResponse:
    return _json(_user_payload(request.user))


@require_POST
@webmail_api
def change_password(request: HttpRequest) -> JsonResponse:
    data = _body(request)
    current = str(data.get('current_password') or '')
    new = str(data.get('new_password') or '')
    if not request.user.check_password(current):
        return _error('Your current password is not correct.', 400, 'wrong_password')
    MailboxService.set_password(request.user.email, new)
    request.user.refresh_from_db()
    update_session_auth_hash(request, request.user)
    return _json({'ok': True})


@require_GET
@webmail_api
def sessions(request: HttpRequest) -> JsonResponse:
    current_key = request.session.session_key
    rows = []
    now = timezone.now()
    for row in Session.objects.filter(expire_date__gte=now):
        try:
            data = row.get_decoded()
        except Exception:
            continue
        if str(data.get('_auth_user_id')) != str(request.user.pk):
            continue
        rows.append(
            {
                'key': row.session_key,
                'device': data.get('webmail_user_agent') or 'Session',
                'current': row.session_key == current_key,
                'last_activity': data.get('last_activity'),
            }
        )
    return _json(rows)


@require_http_methods(['DELETE'])
@webmail_api
def revoke_session(request: HttpRequest, key: str) -> HttpResponse:
    row = Session.objects.filter(session_key=key).first()
    if row is None:
        return _json({'ok': True})
    try:
        data = row.get_decoded()
    except Exception:
        data = {}
    if str(data.get('_auth_user_id')) != str(request.user.pk):
        raise webmail.WebmailError('That session does not exist.', 404)
    if key == request.session.session_key:
        logout(request)
    else:
        row.delete()
    return _json({'ok': True})


@require_GET
@webmail_api
def providers(request: HttpRequest) -> JsonResponse:
    return _json(client_providers.provider_list(_default_mail_host(request)))


@require_http_methods(['GET', 'POST'])
@webmail_api
def accounts(request: HttpRequest) -> JsonResponse:
    if request.method == 'POST':
        account = client_mail.create_account(request.user, _body(request))
        AuditService.record(
            'webmail_account_added',
            user=request.user.email,
            detail=f'{account.email} ({account.provider})',
            severity='info',
        )
        return _json(client_mail.account_payload(account), 201)
    local = webmail.account_payload(request.user, _mailbox(request))
    local['managed'] = True
    rows = [local]
    rows.extend(
        client_mail.account_payload(account)
        for account in ClientAccount.objects.filter(user=request.user, is_active=True)
    )
    return _json(rows)


@require_http_methods(['PATCH', 'DELETE'])
@webmail_api
def account_detail(request: HttpRequest, account_id: str) -> JsonResponse:
    if _is_local(account_id, request):
        if request.method == 'DELETE':
            return _error('Mailboxes are managed by the server.', 405, 'managed')
        _body(request)
        payload = webmail.account_payload(request.user, _mailbox(request))
        payload['managed'] = True
        return _json(payload)
    account = _client_account(request, account_id)
    if account is None:
        raise webmail.WebmailError('That account does not exist.', 404)
    if request.method == 'DELETE':
        email = account.email
        client_mail.delete_account(account)
        AuditService.record(
            'webmail_account_removed',
            user=request.user.email,
            detail=email,
            severity='info',
        )
        return _json({'ok': True})
    updated = client_mail.update_account(account, _body(request))
    return _json(client_mail.account_payload(updated))


@require_POST
@webmail_api
def test_account(request: HttpRequest, account_id: str) -> JsonResponse:
    if _is_local(account_id, request):
        webmail.list_folders(_mailbox(request))
        return _json({'success': True, 'imap': True, 'smtp': True})
    account = _client_account(request, account_id)
    if account is None:
        raise webmail.WebmailError('That account does not exist.', 404)
    return _json({'success': True, **client_mail.test_account(account)})


@require_POST
@webmail_api
def sync_account(request: HttpRequest, account_id: str) -> JsonResponse:
    if _is_local(account_id, request):
        return _json({'synced': 0})
    account = _client_account(request, account_id)
    if account is None:
        raise webmail.WebmailError('That account does not exist.', 404)
    try:
        limit = int(request.GET.get('limit', 100))
    except ValueError:
        limit = 100
    synced = client_mail.sync_account(
        account, folder=request.GET.get('folder', 'INBOX'), limit=limit
    )
    return _json({'synced': synced})


@require_GET
@webmail_api
def folders(request: HttpRequest, account_id: str) -> JsonResponse:
    if _is_local(account_id, request):
        return _json(webmail.list_folders(_mailbox(request)))
    account = _client_account(request, account_id)
    if account is None:
        raise webmail.WebmailError('That account does not exist.', 404)
    return _json(client_mail.list_folders(account))


@require_GET
@webmail_api
def messages(request: HttpRequest, account_id: str) -> JsonResponse:
    try:
        limit = int(request.GET.get('limit', 50))
    except ValueError:
        limit = 50
    try:
        offset = int(request.GET.get('offset', 0))
    except ValueError:
        offset = 0
    if _is_local(account_id, request):
        return _json(
            webmail.list_messages(
                _mailbox(request),
                folder=request.GET.get('folder', 'INBOX'),
                limit=limit,
                offset=offset,
                query=request.GET.get('q', ''),
            )
        )
    account = _client_account(request, account_id)
    if account is None:
        raise webmail.WebmailError('That account does not exist.', 404)
    return _json(
        client_mail.list_messages(
            account,
            folder=request.GET.get('folder', 'INBOX'),
            limit=limit,
            offset=offset,
            query=request.GET.get('q', ''),
        )
    )


@require_http_methods(['GET', 'DELETE'])
@webmail_api
def message_detail(request: HttpRequest, message_id: str) -> JsonResponse:
    client_message = _client_message(request, message_id)
    if client_message is not None:
        account = client_message.account
        if request.method == 'DELETE':
            client_mail.delete(account, message_id)
            return _json({'ok': True})
        return _json(client_mail.message_detail(account, message_id))
    if request.method == 'DELETE':
        webmail.delete_message(_mailbox(request), message_id)
        return _json({'ok': True})
    return _json(webmail.message_detail(_mailbox(request), message_id))


@require_GET
@webmail_api
def attachment(request: HttpRequest, message_id: str, name: str) -> HttpResponse:
    client_message = _client_message(request, message_id)
    if client_message is not None:
        content_type, filename, content = client_mail.attachment(
            client_message.account, message_id, name
        )
    else:
        content_type, filename, content = webmail.attachment(_mailbox(request), message_id, name)
    response = HttpResponse(content, content_type=content_type or 'application/octet-stream')
    response['Content-Disposition'] = content_disposition_header(True, filename)
    response['Cache-Control'] = 'private, no-store'
    response['X-Content-Type-Options'] = 'nosniff'
    return response


@require_POST
@webmail_api
def mark_read(request: HttpRequest, message_id: str) -> JsonResponse:
    seen = request.GET.get('seen', 'true').lower() not in ('0', 'false', 'no')
    client_message = _client_message(request, message_id)
    if client_message is not None:
        client_mail.set_seen(client_message.account, message_id, seen)
    else:
        webmail.set_seen(_mailbox(request), message_id, seen)
    return _json({'ok': True})


@require_POST
@webmail_api
def mark_starred(request: HttpRequest, message_id: str) -> JsonResponse:
    flagged = request.GET.get('flagged', 'true').lower() not in ('0', 'false', 'no')
    client_message = _client_message(request, message_id)
    if client_message is not None:
        client_mail.set_flagged(client_message.account, message_id, flagged)
    else:
        webmail.set_flagged(_mailbox(request), message_id, flagged)
    return _json({'ok': True})


@require_POST
@webmail_api
def archive_message(request: HttpRequest, message_id: str) -> JsonResponse:
    target = request.GET.get('folder', webmail.ARCHIVE_FOLDER)
    client_message = _client_message(request, message_id)
    if client_message is not None:
        client_mail.archive(client_message.account, message_id, target=target)
    else:
        webmail.archive_message(_mailbox(request), message_id, target=target)
    return _json({'ok': True})


@require_POST
@webmail_api
def send_message(request: HttpRequest, account_id: str) -> JsonResponse:
    if _is_local(account_id, request):
        return _json(webmail.send_message(request.user, _mailbox(request), _body(request)))
    account = _client_account(request, account_id)
    if account is None:
        raise webmail.WebmailError('That account does not exist.', 404)
    return _json(client_mail.send(account, _body(request)))


@require_http_methods(['GET', 'PUT'])
@webmail_api
def vacation(request: HttpRequest, account_id: str) -> JsonResponse:
    if not _is_local(account_id, request):
        if _client_account(request, account_id) is None:
            raise webmail.WebmailError('That account does not exist.', 404)
        if request.method == 'PUT':
            return _error(
                'Auto-reply is not available for connected accounts.', 501, 'not_implemented'
            )
        return _json({'enabled': False, 'subject': '', 'body': ''})
    if request.method == 'PUT':
        return _error(
            'Server-side auto-reply is not available in webmail yet.', 501, 'not_implemented'
        )
    return _json({'enabled': False, 'subject': '', 'body': ''})


@require_http_methods(['GET', 'PUT'])
@webmail_api
def forwarding(request: HttpRequest, account_id: str) -> JsonResponse:
    if not _is_local(account_id, request):
        if _client_account(request, account_id) is None:
            raise webmail.WebmailError('That account does not exist.', 404)
        if request.method == 'PUT':
            return _error(
                'Forwarding is not available for connected accounts.', 501, 'not_implemented'
            )
        return _json({'enabled': False, 'forward_to': ''})
    if request.method == 'PUT':
        return _error(
            'Server-side forwarding is not available in webmail yet.', 501, 'not_implemented'
        )
    return _json({'enabled': False, 'forward_to': ''})


@require_GET
@webmail_api
def oauth_url(request: HttpRequest, provider: str) -> JsonResponse:
    try:
        state = client_providers.state_token(request.user.pk, provider)
        url = client_providers.authorization_url(provider, state)
    except client_providers.ProviderError as exc:
        return _error(exc.message, CLIENT_ERROR_STATUS.get(exc.code, 400), exc.code)
    return _json({'url': url})


@require_POST
@webmail_api
def oauth_callback(request: HttpRequest, provider: str) -> JsonResponse:
    data = _body(request)
    account = client_mail.connect_oauth(
        request.user,
        provider,
        code=str(data.get('code') or ''),
        state=str(data.get('state') or ''),
        email=str(data.get('email') or ''),
        label=str(data.get('label') or ''),
    )
    AuditService.record(
        'webmail_account_connected',
        user=request.user.email,
        detail=f'{account.email} ({account.provider})',
        severity='info',
    )
    return _json(client_mail.account_payload(account), 201)


def api_not_found(request: HttpRequest, path: str = '') -> JsonResponse:
    return _error('That API endpoint does not exist.', 404, 'not_found')


def spa(request: HttpRequest, path: str = '') -> HttpResponse:
    index = Path(settings.BASE_DIR) / 'frontend' / 'static' / 'webmail' / 'index.html'
    if not index.is_file():
        return _error(
            'The webmail client has not been built. Run npm.cmd run build in modules/webmail.',
            503,
            'not_built',
        )
    return HttpResponse(index.read_text(encoding='utf-8'), content_type='text/html')


__all__ = [
    'account_detail',
    'accounts',
    'api_not_found',
    'archive_message',
    'attachment',
    'change_password',
    'csrf_token',
    'folders',
    'forwarding',
    'login_view',
    'logout_view',
    'mark_read',
    'mark_starred',
    'me',
    'message_detail',
    'messages',
    'oauth_callback',
    'oauth_url',
    'providers',
    'revoke_session',
    'send_message',
    'sessions',
    'spa',
    'sync_account',
    'test_account',
    'vacation',
]
