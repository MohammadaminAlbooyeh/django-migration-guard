package it.multafacile.rules

import it.multafacile.rules.model.TipoStrada
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class VelocitaRulesTest {

    @Test
    fun `eccesso negativo viene azzerato`() {
        assertEquals(0, VelocitaRules.calcolaEccesso(50, 40))
    }

    @Test
    fun `fino a 10 kmh nessun punto`() {
        val esito = VelocitaRules.valuta(TipoStrada.URBANA, 50, 58)
        assertEquals(8, esito.eccessoKmh)
        assertEquals(0, esito.puntiDecurtati)
        assertNull(esito.sospensionePatenteGiorni)
    }

    @Test
    fun `tra 11 e 40 kmh 3 punti`() {
        val esito = VelocitaRules.valuta(TipoStrada.EXTRAURBANA_SECONDARIA, 90, 120)
        assertEquals(3, esito.puntiDecurtati)
    }

    @Test
    fun `tra 41 e 60 kmh 6 punti e sospensione`() {
        val esito = VelocitaRules.valuta(TipoStrada.AUTOSTRADA, 130, 180)
        assertEquals(6, esito.puntiDecurtati)
        assertEquals(15..30, esito.sospensionePatenteGiorni)
    }

    @Test
    fun `oltre 60 kmh 10 punti`() {
        val esito = VelocitaRules.valuta(TipoStrada.AUTOSTRADA, 130, 200)
        assertEquals(10, esito.puntiDecurtati)
        assertEquals(180..360, esito.sospensionePatenteGiorni)
    }
}
