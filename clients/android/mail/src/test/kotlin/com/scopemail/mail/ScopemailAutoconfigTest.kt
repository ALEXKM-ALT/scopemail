package com.scopemail.mail

import com.scopemail.mail.autoconfig.ProviderDirectory
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertTrue

class ScopemailAutoconfigTest {

    @Test
    fun `scopemail accounts autoconfigure to mail host`() {
        val profiles = ProviderDirectory.profilesFor("test1@scopemail.com")
        assertEquals(2, profiles.size)
        val imap = profiles.first { it.label.endsWith("IMAP") }
        assertEquals("mail.scopemail.com", imap.incoming.server.host)
        assertEquals(993, imap.incoming.server.port)
        assertEquals("mail.scopemail.com", imap.outgoing.host)
        assertEquals(465, imap.outgoing.port)
    }

    @Test
    fun `scopemail online accounts autoconfigure to the online mail host`() {
        val profiles = ProviderDirectory.profilesFor("douglas@scopemail.online")
        assertEquals(2, profiles.size)
        val imap = profiles.first { it.label.endsWith("IMAP") }
        assertEquals("mail.scopemail.online", imap.incoming.server.host)
        assertEquals(993, imap.incoming.server.port)
        assertEquals("mail.scopemail.online", imap.outgoing.host)
        assertEquals(465, imap.outgoing.port)
        // Must not fall through to the unverified heuristic guesses (imap.<domain>, smtp.<domain>).
        assertTrue(profiles.none { it.note?.startsWith("Unverified guess") == true })
    }
}
