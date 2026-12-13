package com.scopemail.mail.model

import com.scopemail.core.domain.error.MailError
import com.scopemail.mail.transport.UntrustedCertificateException

typealias ConnectionSecurity = com.scopemail.core.domain.model.ConnectionSecurity
typealias IncomingProtocol = com.scopemail.core.domain.model.IncomingProtocol
typealias AuthMethod = com.scopemail.core.domain.model.AuthMethod
typealias ServerConfig = com.scopemail.core.domain.model.ServerConfig
typealias IncomingConfig = com.scopemail.core.domain.model.IncomingConfig
typealias Credentials = com.scopemail.core.domain.model.Credentials
typealias Account = com.scopemail.core.domain.model.Account
typealias SyncState = com.scopemail.core.domain.model.SyncState
typealias StoredMessage = com.scopemail.core.domain.model.StoredMessage
typealias OutgoingDraft = com.scopemail.core.domain.model.OutgoingDraft
typealias ConnectionProfile = com.scopemail.core.domain.model.ConnectionProfile
typealias VerifyStep = com.scopemail.core.domain.model.VerifyStep
typealias VerifyReport = com.scopemail.core.domain.model.VerifyReport
typealias MailboxRole = com.scopemail.core.domain.model.MailboxRole
typealias RemoteReference = com.scopemail.core.domain.model.RemoteReference
typealias Mailbox = com.scopemail.core.domain.model.Mailbox
typealias Identity = com.scopemail.core.domain.model.Identity
typealias Attachment = com.scopemail.core.domain.model.Attachment

typealias EmailAddress = com.scopemail.core.domain.model.EmailAddress

class MailException(
    message: String,
    cause: Throwable? = null,
    val error: MailError = cause?.toMailError() ?: MailError.Unknown(message)
) : Exception(message, cause)

fun Throwable.toMailError(): MailError {
    val message = message ?: ""
    generateSequence(this) { it.cause }.take(8).filterIsInstance<UntrustedCertificateException>().firstOrNull()?.let {
        return MailError.CertificateUntrusted(it.host, it.sha256, it.subject)
    }
    return when {
        this is java.net.SocketTimeoutException -> MailError.Timeout
        this is java.io.IOException && message.contains("timed out", true) -> MailError.Timeout
        this is java.io.EOFException -> MailError.NetworkUnavailable
        this is java.io.IOException -> MailError.NetworkUnavailable
        listOf(
            "authentication failed", "authenticationfailed", "[auth]", "invalid credentials",
            "login failed", "wrong password", "authenticate", "access token", "oauth"
        ).any { message.contains(it, true) } -> MailError.AuthenticationRequired
        listOf("rate limit", "too many", "try again later").any { message.contains(it, true) } -> MailError.RateLimited
        listOf("quota", "over quota", "insufficient system storage").any { message.contains(it, true) } -> MailError.QuotaExceeded
        listOf("recipient", "relay access denied", "no such user", "user unknown").any { message.contains(it, true) } -> MailError.InvalidRecipient
        listOf("rejected", "blocked", "spam").any { message.contains(it, true) } -> MailError.SubmissionRejected
        listOf("permission denied", "not permitted").any { message.contains(it, true) } -> MailError.PermissionDenied
        listOf("does not support", "not advertised", "unsupported").any { message.contains(it, true) } -> MailError.UnsupportedCapability
        else -> MailError.Unknown(message)
    }
}
