"""URLs for the ScopeMail webmail SPA and its session API."""

from django.urls import path

from .web import webmail

app_name = 'webmail'

urlpatterns = [
    path('api/auth/csrf', webmail.csrf_token, name='csrf'),
    path('api/auth/demo', webmail.demo_login, name='demo_login'),
    path('api/auth/login', webmail.login_view, name='login'),
    path('api/auth/logout', webmail.logout_view, name='logout'),
    path('api/account/me', webmail.me, name='me'),
    path('api/account/change-password', webmail.change_password, name='change_password'),
    path('api/account/sessions', webmail.sessions, name='sessions'),
    path('api/account/sessions/<str:key>', webmail.revoke_session, name='revoke_session'),
    path('api/mail-gateway/providers', webmail.providers, name='providers'),
    path('api/mail-gateway/accounts', webmail.accounts, name='accounts'),
    path(
        'api/mail-gateway/accounts/<str:account_id>',
        webmail.account_detail,
        name='account_detail',
    ),
    path(
        'api/mail-gateway/accounts/<str:account_id>/test',
        webmail.test_account,
        name='test_account',
    ),
    path(
        'api/mail-gateway/accounts/<str:account_id>/sync',
        webmail.sync_account,
        name='sync_account',
    ),
    path(
        'api/mail-gateway/accounts/<str:account_id>/folders',
        webmail.folders,
        name='folders',
    ),
    path(
        'api/mail-gateway/accounts/<str:account_id>/messages',
        webmail.messages,
        name='messages',
    ),
    path(
        'api/mail-gateway/accounts/<str:account_id>/send',
        webmail.send_message,
        name='send',
    ),
    path(
        'api/mail-gateway/accounts/<str:account_id>/vacation',
        webmail.vacation,
        name='vacation',
    ),
    path(
        'api/mail-gateway/accounts/<str:account_id>/forwarding',
        webmail.forwarding,
        name='forwarding',
    ),
    path(
        'api/mail-gateway/messages/<str:message_id>',
        webmail.message_detail,
        name='message_detail',
    ),
    path(
        'api/mail-gateway/messages/<str:message_id>/attachments/<path:name>',
        webmail.attachment,
        name='attachment',
    ),
    path(
        'api/mail-gateway/messages/<str:message_id>/read',
        webmail.mark_read,
        name='mark_read',
    ),
    path(
        'api/mail-gateway/messages/<str:message_id>/star',
        webmail.mark_starred,
        name='mark_starred',
    ),
    path(
        'api/mail-gateway/messages/<str:message_id>/archive',
        webmail.archive_message,
        name='archive',
    ),
    path(
        'api/mail-gateway/oauth/<str:provider>/url',
        webmail.oauth_url,
        name='oauth_url',
    ),
    path(
        'api/mail-gateway/oauth/<str:provider>/callback',
        webmail.oauth_callback,
        name='oauth_callback',
    ),
    path('api/<path:path>', webmail.api_not_found, name='api_not_found'),
    path('', webmail.spa, name='index'),
    path('<path:path>', webmail.spa, name='spa'),
]
