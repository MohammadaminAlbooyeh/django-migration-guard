package it.multafacile.rules

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class ScontoRulesTest {

    @Test
    fun `sconto 30 percento entro 5 giorni`() {
        assertEquals(70.0, ScontoRules.calcolaImportoScontato(100.0, 5)!!, 0.001)
    }

    @Test
    fun `nessuno sconto oltre 5 giorni`() {
        assertNull(ScontoRules.calcolaImportoScontato(100.0, 6))
    }

    @Test
    fun `termine rapido`() {
        assertTrue(ScontoRules.isEntroTermineRapido(0))
        assertTrue(ScontoRules.isEntroTermineRapido(5))
        assertFalse(ScontoRules.isEntroTermineRapido(6))
    }
}
