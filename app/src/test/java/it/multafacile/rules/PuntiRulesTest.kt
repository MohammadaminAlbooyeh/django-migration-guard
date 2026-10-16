package it.multafacile.rules

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class PuntiRulesTest {

    @Test
    fun `decurtazione standard`() {
        assertEquals(15, PuntiRules.calcolaPuntiResidui(20, 5, neopatentato = false))
    }

    @Test
    fun `neopatentato decurtazione maggiorata`() {
        assertEquals(13, PuntiRules.calcolaPuntiResidui(20, 5, neopatentato = true))
    }

    @Test
    fun `punti non scendono sotto zero`() {
        assertEquals(0, PuntiRules.calcolaPuntiResidui(3, 10, neopatentato = false))
    }

    @Test
    fun `patente a rischio sotto 6 punti`() {
        assertTrue(PuntiRules.isPatenteARischio(5))
        assertFalse(PuntiRules.isPatenteARischio(6))
    }

    @Test
    fun `patente revocata a zero`() {
        assertTrue(PuntiRules.isPatenteRevocata(0))
        assertFalse(PuntiRules.isPatenteRevocata(1))
    }
}
