package it.multafacile.rules

import org.junit.Assert.assertEquals
import org.junit.Test

class MaggiorazioniRulesTest {

    @Test
    fun `nessuna maggiorazione entro 60 giorni`() {
        assertEquals(100.0, MaggiorazioniRules.applicaMaggiorazioneRitardo(100.0, 60), 0.001)
    }

    @Test
    fun `maggiorazione 10 percento oltre 60 giorni`() {
        assertEquals(110.0, MaggiorazioniRules.applicaMaggiorazioneRitardo(100.0, 61), 0.001)
    }

    @Test
    fun `recidiva aumenta del 20 percento`() {
        assertEquals(120.0, MaggiorazioniRules.applicaRecidiva(100.0, true), 0.001)
    }

    @Test
    fun `senza recidiva importo invariato`() {
        assertEquals(100.0, MaggiorazioniRules.applicaRecidiva(100.0, false), 0.001)
    }
}
